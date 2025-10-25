from django.contrib import admin
from django.utils.html import format_html

from .models import Film, FilmPerson, Media, Review, Favorite, Playlist, FilmView


class FilmPersonInline(admin.TabularInline):
    """Встроенный администратор для участия персон в фильмах"""
    model = FilmPerson
    raw_id_fields = ('person',)
    extra = 1
    fields = ('person', 'role', 'character_name', 'credit_order')


@admin.register(Film)
class FilmAdmin(admin.ModelAdmin):
    """Администратор для фильмов"""
    list_display = ('cover_thumb', 'russian_title', 'original_title', 'genres_list', 'release_date', 'status', 'avg_rating_display')
    list_filter = ('status', 'genres', 'country', 'release_date')
    search_fields = ('russian_title', 'original_title', 'genres__name')
    inlines = (FilmPersonInline,)
    date_hierarchy = 'release_date'
    filter_horizontal = ('genres',)
    raw_id_fields = ('country',)
    readonly_fields = ('created_at', 'updated_at', 'cover_thumb', 'slug')
    list_display_links = ('russian_title',)
    fieldsets = (
        ('Основная информация', {
            'fields': ('russian_title', 'original_title', 'slug', 'status')
        }),
        ('Описание', {
            'fields': ('synopsis',)
        }),
        ('Детали', {
            'fields': ('release_date', 'runtime', 'language', 'country', 'age_rating', 'poster', 'trailer_url')
        }),
        ('Категории', {
            'fields': ('genres',)
        }),
        ('Временные метки', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def cover_thumb(self, obj):
        """Миниатюра постера"""
        if obj.poster:
            return format_html(
                '<img src="{}" style="height: 80px; border-radius: 6px;" />',
                obj.poster.url
            )
        return "—"
    cover_thumb.short_description = "Постер"

    @admin.display(ordering='russian_title', description='Средний рейтинг')
    def avg_rating_display(self, obj):
        """Отображение среднего рейтинга"""
        return obj.avg_rating() or '-'

    def genres_list(self, obj):
        """Список жанров"""
        return ", ".join([c.name for c in obj.genres.all()])
    genres_list.short_description = "Жанры"


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """Администратор для отзывов"""
    list_display = ('film', 'user', 'rating', 'is_moderated', 'is_spam', 'created_at')
    list_filter = ('rating', 'is_moderated', 'is_spam', 'created_at')
    search_fields = ('film__russian_title', 'user__username', 'text')
    raw_id_fields = ('film', 'user')
    readonly_fields = ('created_at', 'updated_at')
    actions = ['make_moderated', 'mark_as_spam']
    fieldsets = (
        ('Информация об отзыве', {
            'fields': ('film', 'user', 'rating', 'text')
        }),
        ('Модерация', {
            'fields': ('is_moderated', 'is_spam')
        }),
        ('Временные метки', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    @admin.action(description='Пометить как проверённые')
    def make_moderated(self, request, queryset):
        """Пометить отзывы как проверённые"""
        updated = queryset.update(is_moderated=True)
        self.message_user(request, f'{updated} рецензий помечено')

    @admin.action(description='Пометить как спам')
    def mark_as_spam(self, request, queryset):
        """Пометить отзывы как спам"""
        updated = queryset.update(is_spam=True)
        self.message_user(request, f'{updated} рецензий помечено как спам')


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    """Администратор для избранного"""
    list_display = ('user', 'film', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'film__russian_title')
    raw_id_fields = ('user', 'film')
    readonly_fields = ('created_at',)
    date_hierarchy = 'created_at'


@admin.register(Playlist)
class PlaylistAdmin(admin.ModelAdmin):
    """Администратор для плейлистов"""
    list_display = ('title', 'user', 'films_count', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'title', 'description')
    filter_horizontal = ('films',)
    raw_id_fields = ('user',)
    readonly_fields = ('created_at', 'updated_at')
    date_hierarchy = 'created_at'

    def films_count(self, obj):
        """Количество фильмов в плейлисте"""
        return obj.films.count()
    films_count.short_description = 'Количество фильмов'


@admin.register(FilmView)
class FilmViewAdmin(admin.ModelAdmin):
    """Администратор для просмотров фильмов"""
    list_display = ('user', 'film', 'watched_at', 'duration_watched')
    list_filter = ('watched_at',)
    search_fields = ('user__username', 'film__russian_title')
    raw_id_fields = ('user', 'film')
    readonly_fields = ('watched_at',)
    date_hierarchy = 'watched_at'
