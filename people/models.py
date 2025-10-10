from django.db import models
from django.urls import reverse
class Person(models.Model):
    full_name = models.CharField('Полное имя', max_length=200)
    slug = models.SlugField('slug', max_length=220, unique=True)
    birth_date = models.DateField('Дата рождения', blank=True, null=True)
    death_date = models.DateField('Дата смерти', blank=True, null=True)
    biography = models.TextField('Биография', blank=True, null=True)
    photo = models.ImageField('Фото', upload_to='persons/', blank=True, null=True)
    class Meta:
        verbose_name = 'Персона'
        verbose_name_plural = 'Персоны'
        ordering = ['full_name']
    def __str__(self):
        return self.full_name
    def get_absolute_url(self):
        return reverse('people:person_detail', args=[self.pk])
