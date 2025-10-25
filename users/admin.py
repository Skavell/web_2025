from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Администратор для пользователей"""
    list_display = ('username', 'email', 'first_name', 'last_name', 'get_role_display', 'is_active', 'is_blocked', 'date_joined')
    list_filter = ('is_active', 'is_blocked', 'is_staff', 'groups', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    readonly_fields = ('date_joined', 'last_login', 'created_at', 'updated_at', 'get_role_display')
    date_hierarchy = 'date_joined'
    actions = ['block_users', 'unblock_users', 'make_staff', 'remove_staff']

    fieldsets = BaseUserAdmin.fieldsets + (
        ('Дополнительно', {
            'fields': ('avatar', 'bio', 'is_blocked', 'get_role_display', 'created_at', 'updated_at')
        }),
    )

    @admin.display(description='Роль')
    def get_role_display(self, obj):
        """Отображение роли пользователя"""
        return obj.get_role_display()

    @admin.action(description='Заблокировать выбранных пользователей')
    def block_users(self, request, queryset):
        """Заблокировать выбранных пользователей"""
        updated = queryset.update(is_blocked=True)
        self.message_user(request, f'{updated} пользователей заблокировано')

    @admin.action(description='Разблокировать выбранных пользователей')
    def unblock_users(self, request, queryset):
        """Разблокировать выбранных пользователей"""
        updated = queryset.update(is_blocked=False)
        self.message_user(request, f'{updated} пользователей разблокировано')

    # @admin.action(description='Сделать администратором')
    # def make_staff(self, request, queryset):
    #     """Сделать выбранных пользователей администраторами"""
    #     updated = queryset.update(is_staff=True)
    #     self.message_user(request, f'{updated} пользователей сделаны администраторами')
    #
    # @admin.action(description='Убрать права администратора')
    # def remove_staff(self, request, queryset):
    #     """Убрать права администратора"""
    #     updated = queryset.filter(is_staff=True).update(is_staff=False)
    #     self.message_user(request, f'{updated} пользователей больше не администраторы')
