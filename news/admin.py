from django.contrib import admin
from .models import NewsArticle


@admin.register(NewsArticle)
class NewsAdmin(admin.ModelAdmin):
    """Администратор для новостей"""
    list_display = ('title', 'author', 'published_at', 'is_published')
    list_filter = ('is_published', 'published_at')
    search_fields = ('title', 'author', 'content')
    readonly_fields = ('created_at', 'updated_at')
    date_hierarchy = 'published_at'
    prepopulated_fields = {'slug': ('title',)}
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'slug', 'author', 'content')
        }),
        ('Публикация', {
            'fields': ('is_published', 'published_at')
        }),
        ('Временные метки', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
