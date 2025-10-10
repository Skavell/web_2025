from django.contrib import admin
from .models import NewsArticle
@admin.register(NewsArticle)
class NewsAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'published_at', 'is_published')
    search_fields = ('title', 'author')
