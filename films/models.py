from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.db.models import Avg
from core.models import Genre, Country, Role
from people.models import Person
from users.models import User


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


    def __str__(self):
        return f"{self.russian_title} ({self.release_date.year if self.release_date else '—'})"


    def get_absolute_url(self):
        return reverse('films:film_detail', args=[self.pk])


    def avg_rating(self):
        return self.reviews.aggregate(avg=Avg('rating'))['avg']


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
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField('Оценка', choices=[(i, str(i)) for i in range(1, 11)])
    text = models.TextField('Текст рецензии', blank=True, null=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)
    is_moderated = models.BooleanField('Проверено модератором', default=False)
    class Meta:
        verbose_name = 'Рецензия'
        verbose_name_plural = 'Рецензии'
        ordering = ['-created_at']
    def __str__(self):
        return f"{self.user} — {self.film} ({self.rating})"


class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    film = models.ForeignKey(Film, on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField('Добавлено', auto_now_add=True)
    class Meta:
        verbose_name = 'Избранное'
        verbose_name_plural = 'Избранное'
        unique_together = ('user', 'film')
    def __str__(self):
        return f"{self.user} → {self.film}"
