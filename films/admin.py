from django.contrib import admin
from django.utils.html import format_html

from .models import Film, FilmPerson, Media, Review, Favorite


class FilmPersonInline(admin.TabularInline):
    model = FilmPerson
    raw_id_fields = ('person',)
    extra = 1


@admin.register(Film)
class FilmAdmin(admin.ModelAdmin):
    list_display = ('cover_thumb', 'russian_title', 'original_title', 'release_date', 'status', 'avg_rating_display')
    list_filter = ('status', 'genres', 'country')
    search_fields = ('russian_title', 'original_title', 'genres__name')
    inlines = (FilmPersonInline,)
    date_hierarchy = 'release_date'
    filter_horizontal = ('genres',)
    raw_id_fields = ('country',)
    readonly_fields = ('created_at', 'updated_at')
    list_display_links = ('russian_title',)

    def cover_thumb(self, obj):
        if obj.poster:
            return format_html('<img src="{}" style="height: 80px; border-radius: 6px;" />', obj.poster.url)
        return "—"
    cover_thumb.short_description = "Постер"

    @admin.display(ordering='russian_title', description='Средний рейтинг')
    def avg_rating_display(self, obj):
        return obj.avg_rating() or '-'


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('film', 'user', 'rating', 'created_at', 'is_moderated')
    list_filter = ('rating', 'is_moderated')
    search_fields = ('film__russian_title', 'user__username')
    raw_id_fields = ('film', 'user')
    actions = ['make_moderated']
    @admin.action(description='Пометить как проверённые')
    def make_moderated(self, request, queryset):
        updated = queryset.update(is_moderated=True)
        self.message_user(request, f'{updated} рецензий помечено')


@admin.register(Media)
class MediaAdmin(admin.ModelAdmin):
    list_display = ('film', 'type', 'file', 'created_at')
    raw_id_fields = ('film',)


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'film', 'created_at')
    raw_id_fields = ('user', 'film')
