from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name='Аватар')
    bio = models.TextField(blank=True, null=True, verbose_name='О себе')
    is_blocked = models.BooleanField('Заблокирован', default=False)
    created_at = models.DateTimeField('Дата регистрации', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return self.get_full_name() or self.username

    def is_admin(self):
        """Проверка, является ли пользователь администратором"""
        return self.groups.filter(name='Администраторы').exists()

    def is_moderator(self):
        """Проверка, является ли пользователь модератором"""
        return self.groups.filter(name='Модераторы').exists()

    def get_role_display(self):
        """Получить отображаемую роль пользователя"""
        if self.groups.filter(name='Администраторы'):
            return 'Администратор'
        elif self.groups.filter(name='Модераторы').exists():
            return 'Модератор'
        else:
            return 'Пользователь'
