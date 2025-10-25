from django.db import models
from django.db.models import Avg
from django.urls import reverse
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from core.models import Genre, Country, Role
from people.models import Person
from users.models import User
from .utils import FORBIDDEN_WORDS, generate_unique_slug


class PublishedManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(status=Film.Status.RELEASED)


class Film(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'DRAFT', 'Черновик'
        RELEASED = 'RELEASED', 'Выпущен'
        ARCHIVED = 'ARCHIVED', 'Архив'

    russian_title = models.CharField('Русское название', max_length=200)
    original_title = models.CharField('Оригинальное название', max_length=200, blank=True, null=True)
    slug = models.SlugField('slug', max_length=220, unique=True)
    synopsis = models.TextField('Синопсис', blank=True, null=True)
    release_date = models.DateField('Дата релиза', blank=True, null=True)
    runtime = models.PositiveIntegerField('Длительность (мин)', blank=True, null=True)
    language = models.CharField('Язык', max_length=50, blank=True, null=True)
    country = models.ForeignKey(Country, on_delete=models.SET_NULL, null=True, verbose_name='Страна')
    age_rating = models.CharField('Возрастной рейтинг', max_length=10, blank=True, null=True)
    status = models.CharField('Статус', max_length=20, choices=Status.choices, default=Status.DRAFT)
    poster = models.ImageField('Постер', upload_to='posters/', blank=True, null=True)
    trailer_url = models.URLField('URL трейлера', blank=True, null=True)
    genres = models.ManyToManyField(Genre, related_name='films', blank=True, verbose_name='Жанры')
    created_at = models.DateTimeField('Создано', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)

    objects = models.Manager()
    published = PublishedManager()

    class Meta:
        verbose_name = 'Фильм'
        verbose_name_plural = 'Фильмы'
        ordering = ['-release_date', 'russian_title']
        unique_together = ('russian_title', 'release_date')

    def __str__(self):
        return f"{self.russian_title} ({self.release_date.year if self.release_date else '—'})"

    def save(self, *args, **kwargs):
        """Автоматически генерирует уникальный слаг если он не указан"""
        if not self.slug:
            self.slug = generate_unique_slug(self.russian_title)
        else:
            # Проверяем, изменилось ли название - если да, обновляем слаг
            try:
                old_instance = Film.objects.get(pk=self.pk)
                if old_instance.russian_title != self.russian_title:
                    self.slug = generate_unique_slug(self.russian_title, exclude_id=self.pk)
            except Film.DoesNotExist:
                # Это новый фильм, слаг уже установлен выше
                pass

        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('films:film_detail', args=[self.slug])

    def clean(self):
        """Валидация уникальности фильма по названию и году выпуска"""
        if self.release_date:
            year = self.release_date.year
            existing = Film.objects.filter(
                russian_title=self.russian_title,
                release_date__year=year
            ).exclude(pk=self.pk)

            if existing.exists():
                raise ValidationError(
                    _('Фильм с таким названием и годом выпуска уже существует в каталоге.'),
                    code='duplicate_film'
                )

    def avg_rating(self):
        """Получить средний рейтинг фильма (только проверенные и не спам отзывы)"""
        avg = self.reviews.filter(
            is_moderated=True,
            is_spam=False
        ).aggregate(avg=Avg('rating'))['avg']
        return round(avg, 1) if avg else None

    def get_formatted_duration(self):
        """Получить отформатированную длительность фильма"""
        if not self.runtime:
            return '—'
        hours = self.runtime // 60
        minutes = self.runtime % 60
        if hours == 0:
            return f'{minutes}м'
        return f'{hours}ч {minutes}м'

    def get_views_count(self):
        """Получить количество просмотров"""
        return self.views.count()


class FilmPerson(models.Model):
    film = models.ForeignKey(Film, on_delete=models.CASCADE, related_name='film_people')
    person = models.ForeignKey(Person, on_delete=models.CASCADE, related_name='person_films')
    role = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True)
    character_name = models.CharField('Персонаж', max_length=200, blank=True, null=True)
    credit_order = models.PositiveIntegerField('Порядок в титрах', default=0)

    class Meta:
        verbose_name = 'Участие персоны в фильме'
        verbose_name_plural = 'Участие персон в фильмах'
        ordering = ['credit_order']
        unique_together = ('film', 'person', 'role', 'character_name')

    def __str__(self):
        return f"{self.person} → {self.film} ({self.role})"


class Media(models.Model):
    class Type(models.TextChoices):
        POSTER = 'POSTER', 'Постер'
        SCREENSHOT = 'SCREEN', 'Скриншот'
        TRAILER = 'TRAILER', 'Трейлер'
        SUBTITLE = 'SUB', 'Субтитры'
        OTHER = 'OTHER', 'Другое'

    film = models.ForeignKey(Film, on_delete=models.CASCADE, related_name='media', null=True, blank=True)
    type = models.CharField('Тип', max_length=20, choices=Type.choices, default=Type.OTHER)
    file = models.FileField('Файл / URL', upload_to='media_files/', blank=True, null=True)
    created_at = models.DateTimeField('Загружено', auto_now_add=True)

    class Meta:
        verbose_name = 'Медиафайл'
        verbose_name_plural = 'Медиафайлы'

    def __str__(self):
        return f"{self.type} — {self.film}"


class Review(models.Model):
    film = models.ForeignKey(Film, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='film_reviews')
    rating = models.PositiveSmallIntegerField(
        'Оценка',
        choices=[(i, str(i)) for i in range(1, 11)]
    )
    text = models.TextField('Текст рецензии', blank=True, null=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)
    is_moderated = models.BooleanField('Проверено модератором', default=False)
    is_spam = models.BooleanField('Отмечено как спам', default=False)

    class Meta:
        verbose_name = 'Рецензия'
        verbose_name_plural = 'Рецензии'
        ordering = ['-created_at']
        unique_together = ('film', 'user')

    def __str__(self):
        return f"{self.user} — {self.film} ({self.rating})"

    def clean(self):
        """Валидация содержания отзыва на запрещённые слова"""
        if self.text:
            text_lower = self.text.lower()
            for word in FORBIDDEN_WORDS:
                if word in text_lower:
                    raise ValidationError(
                        _('Отзыв содержит запрещённые слова или выражения.'),
                        code='forbidden_content'
                    )


class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorite_films')
    film = models.ForeignKey(Film, on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField('Добавлено', auto_now_add=True)

    class Meta:
        verbose_name = 'Избранное'
        verbose_name_plural = 'Избранное'
        unique_together = ('user', 'film')

    def __str__(self):
        return f"{self.user} → {self.film}"


class Playlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='playlists')
    title = models.CharField('Название', max_length=200)
    description = models.TextField('Описание', blank=True, null=True)
    films = models.ManyToManyField(Film, related_name='in_playlists', blank=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)

    class Meta:
        verbose_name = 'Плейлист'
        verbose_name_plural = 'Плейлисты'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user} — {self.title}"


class FilmView(models.Model):
    """Модель для отслеживания просмотров фильмов"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='film_views')
    film = models.ForeignKey(Film, on_delete=models.CASCADE, related_name='views')
    watched_at = models.DateTimeField('Просмотрено', auto_now_add=True)
    duration_watched = models.PositiveIntegerField('Просмотрено минут', null=True, blank=True)

    class Meta:
        verbose_name = 'Просмотр фильма'
        verbose_name_plural = 'Просмотры фильмов'
        ordering = ['-watched_at']

    def __str__(self):
        return f"{self.user} смотрел {self.film}"
