from django.db import models
class Genre(models.Model):
    name = models.CharField('Жанр', max_length=100, unique=True)
    slug = models.SlugField('slug', max_length=120, unique=True)
    class Meta:
        verbose_name = 'Жанр'
        verbose_name_plural = 'Жанры'
        ordering = ['name']
    def __str__(self):
        return self.name

class Country(models.Model):
    name = models.CharField('Страна', max_length=100)
    iso_code = models.CharField('ISO', max_length=2, blank=True, null=True)
    class Meta:
        verbose_name = 'Страна'
        verbose_name_plural = 'Страны'
        ordering = ['name']
    def __str__(self):
        return self.name

class Role(models.Model):
    name = models.CharField('Роль', max_length=50)
    class Meta:
        verbose_name = 'Роль в фильме'
        verbose_name_plural = 'Роли в фильмах'
    def __str__(self):
        return self.name
