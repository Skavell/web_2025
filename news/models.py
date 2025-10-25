from django.db import models
from django.urls import reverse


class NewsArticle(models.Model):
    title = models.CharField('Заголовок', max_length=250)
    slug = models.SlugField(unique=True)
    content = models.TextField('Контент')
    author = models.CharField('Автор', max_length=200)
    published_at = models.DateTimeField('Опубликовано', blank=True, null=True)
    is_published = models.BooleanField('Опубликовано', default=False)
    created_at = models.DateTimeField('Создано', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)

    class Meta:
        verbose_name = 'Новость'
        verbose_name_plural = 'Новости'
        ordering = ['-published_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('news:article_detail', kwargs={'slug': self.slug})
