"""
Централизованные утилиты для проверки прав доступа и авторизации.

Этот модуль содержит все функции и классы для проверки прав пользователя.
Используется во всех представлениях, сериализаторах и миксинах.
"""
from django.contrib.auth import get_user_model
from rest_framework.permissions import BasePermission, SAFE_METHODS

User = get_user_model()


# ============================================================================
# ФУНКЦИИ ПРОВЕРКИ ПРАВ
# ============================================================================

def is_admin(user):
    """
    Проверить, является ли пользователь администратором.
    
    Администратор - это пользователь с is_staff=True, is_superuser=True
    или входящий в группу 'Администраторы'.
    
    Args:
        user: Объект пользователя или None
        
    Returns:
        bool: True если пользователь администратор, иначе False
    """
    if not user or not user.is_authenticated:
        return False
    
    return (
        user.is_staff or 
        user.is_superuser or 
        user.groups.filter(name='Администраторы').exists()
    )


def is_moderator(user):
    """
    Проверить, является ли пользователь модератором.
    
    Args:
        user: Объект пользователя или None
        
    Returns:
        bool: True если пользователь модератор, иначе False
    """
    if not user or not user.is_authenticated:
        return False
    
    return user.groups.filter(name='Модераторы').exists()


def is_admin_or_moderator(user):
    """
    Проверить, является ли пользователь администратором или модератором.
    
    Args:
        user: Объект пользователя или None
        
    Returns:
        bool: True если пользователь администратор или модератор, иначе False
    """
    return is_admin(user) or is_moderator(user)


def is_owner(user, obj):
    """
    Проверить, является ли пользователь владельцем объекта.
    
    Объект должен иметь поле 'user'.
    
    Args:
        user: Объект пользователя
        obj: Объект для проверки владельца
        
    Returns:
        bool: True если пользователь является владельцем, иначе False
    """
    if not user or not hasattr(obj, 'user'):
        return False
    
    return obj.user == user


def is_owner_or_admin(user, obj):
    """
    Проверить, является ли пользователь владельцем объекта или администратором.
    
    Args:
        user: Объект пользователя
        obj: Объект для проверки владельца
        
    Returns:
        bool: True если пользователь владелец или администратор, иначе False
    """
    return is_owner(user, obj) or is_admin(user)


def get_user_role_info(user):
    """
    Получить информацию о роли пользователя.
    
    Args:
        user: Объект пользователя
        
    Returns:
        dict: Словарь с информацией о правах пользователя
    """
    if not user or not user.is_authenticated:
        return {
            'is_admin': False,
            'is_moderator': False,
            'is_authenticated': False,
        }
    
    return {
        'is_admin': is_admin(user),
        'is_moderator': is_moderator(user),
        'is_authenticated': True,
        'is_staff': user.is_staff,
        'is_superuser': user.is_superuser,
    }


def is_user_blocked(user):
    """
    Проверить, заблокирован ли пользователь.

    Args:
        user: Объект пользователя или None

    Returns:
        bool: True если пользователь заблокирован, иначе False
    """
    if not user or not user.is_authenticated:
        return False

    return getattr(user, 'is_blocked', False)


def can_user_access_api(user):
    """
    Проверить, может ли пользователь получить доступ к API.

    Пользователь не может получить доступ если:
    - Не аутентифицирован
    - Заблокирован
    - Неактивен (is_active=False)

    Args:
        user: Объект пользователя или None

    Returns:
        bool: True если пользователь может получить доступ, иначе False
    """
    if not user or not user.is_authenticated:
        return False

    return user.is_active and not is_user_blocked(user)


# ============================================================================
# REST FRAMEWORK PERMISSIONS
# ============================================================================

class IsAdmin(BasePermission):
    """
    Разрешить доступ только администраторам.
    """
    message = 'Только администраторы могут выполнить это действие.'
    
    def has_permission(self, request, view):
        return is_admin(request.user)


class IsModerator(BasePermission):
    """
    Разрешить доступ только модераторам.
    """
    message = 'Только модераторы могут выполнить это действие.'
    
    def has_permission(self, request, view):
        return is_moderator(request.user)


class IsAdminOrModerator(BasePermission):
    """
    Разрешить доступ администраторам и модераторам.
    """
    message = 'Только администраторы и модераторы могут выполнить это действие.'
    
    def has_permission(self, request, view):
        return is_admin_or_moderator(request.user)


class IsOwner(BasePermission):
    """
    Разрешить доступ только владельцу объекта.
    """
    message = 'Вы не можете редактировать чужой объект.'
    
    def has_object_permission(self, request, view, obj):
        return is_owner(request.user, obj)


class IsOwnerOrAdmin(BasePermission):
    """
    Разрешить доступ владельцу объекта или администратору.
    """
    message = 'Вы не имеете прав на это действие.'
    
    def has_object_permission(self, request, view, obj):
        return is_owner_or_admin(request.user, obj)


class IsOwnerOrReadOnly(BasePermission):
    """
    Разрешить чтение всем, редактирование только владельцу.
    """
    
    def has_object_permission(self, request, view, obj):
        # Чтение разрешено для любого запроса
        if request.method in SAFE_METHODS:
            return True
        
        # Редактирование разрешено только владельцу
        return is_owner(request.user, obj)


class IsNotBlocked(BasePermission):
    """
    Разрешить доступ только активным и не заблокированным пользователям.
    """
    message = 'Ваш аккаунт заблокирован.'

    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return True  # Пропускаем для аноним, их проверит IsAuthenticated

        return can_user_access_api(request.user)


# ============================================================================
# МИКСИНЫ ДЛЯ ПРЕДСТАВЛЕНИЙ
# ============================================================================

class AdminOrModeratorMixin:
    """
    Миксин для проверки прав администратора или модератора.
    
    Используется в методах представлений для проверки прав.
    
    Пример:
        def some_method(self, request):
            if not self.check_admin_or_moderator_permission(request.user):
                return Response({'detail': 'Forbidden'}, status=403)
    """
    
    @staticmethod
    def check_admin_permission(user):
        """Проверить права администратора."""
        return is_admin(user)
    
    @staticmethod
    def check_moderator_permission(user):
        """Проверить права модератора."""
        return is_moderator(user)
    
    @staticmethod
    def check_admin_or_moderator_permission(user):
        """Проверить права администратора или модератора."""
        return is_admin_or_moderator(user)
    
    @staticmethod
    def check_owner_permission(user, obj):
        """Проверить, является ли пользователь владельцем."""
        return is_owner(user, obj)
    
    @staticmethod
    def check_owner_or_admin_permission(user, obj):
        """Проверить, является ли пользователь владельцем или администратором."""
        return is_owner_or_admin(user, obj)


class OwnerOrAdminPermissionMixin:
    """
    Миксин для проверки прав владельца объекта или администратора в методах.

    Используется в get_object() методах представлений.
    """

    def check_object_permission(self, user, obj, permission_message="Вы не имеете прав на это действие."):
        """
        Проверить, может ли пользователь редактировать объект.

        Args:
            user: Пользователь для проверки
            obj: Объект с полем 'user'
            permission_message: Сообщение об ошибке

        Returns:
            Ничего не возвращает, но выбрасывает PermissionDenied если нет прав
        """
        from django.core.exceptions import PermissionDenied

        if not is_owner_or_admin(user, obj):
            raise PermissionDenied(permission_message)


# ============================================================================
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ДЛЯ СЕРИАЛИЗАТОРОВ
# ============================================================================

def get_user_admin_status(user):
    """
    Получить статус администратора пользователя для API ответов.
    
    Args:
        user: Объект пользователя
        
    Returns:
        bool: True если администратор, иначе False
    """
    return is_admin(user)


def get_user_moderator_status(user):
    """
    Получить статус модератора пользователя для API ответов.
    
    Args:
        user: Объект пользователя
        
    Returns:
        bool: True если модератор, иначе False
    """
    return is_moderator(user)
