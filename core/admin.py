from django.contrib import admin
from .models import Genre, Country, Role


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    """Администратор для жанров"""
    list_display = ('name', 'slug')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    """Администратор для стран"""
    list_display = ('name', 'iso_code')
    search_fields = ('name', 'iso_code')
    ordering = ('name',)


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    """Администратор для ролей"""
    list_display = ('name',)
    search_fields = ('name',)
