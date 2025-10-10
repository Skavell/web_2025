from django.contrib import admin
from .models import Genre, Country, Role
@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ('name', 'iso_code')
@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ('name',)
