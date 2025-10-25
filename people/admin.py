from django.contrib import admin
from django.utils.html import format_html
from .models import Person


@admin.register(Person)
class PersonAdmin(admin.ModelAdmin):
    """Администратор для персон"""
    list_display = ('full_name', 'photo_thumb', 'birth_date', 'death_date')
    list_filter = ('birth_date', 'death_date')
    search_fields = ('full_name', 'biography')
    readonly_fields = ('photo_thumb',)
    prepopulated_fields = {'slug': ('full_name',)}
    fieldsets = (
        ('Основная информация', {
            'fields': ('full_name', 'slug', 'birth_date', 'death_date')
        }),
        ('Биография', {
            'fields': ('biography',)
        }),
        ('Фото', {
            'fields': ('photo', 'photo_thumb')
        }),
    )

    def photo_thumb(self, obj):
        """Миниатюра фото"""
        if obj.photo:
            return format_html(
                '<img src="{}" style="height: 80px; border-radius: 6px;" />',
                obj.photo.url
            )
        return "—"
    photo_thumb.short_description = "Превью фото"
