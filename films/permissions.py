"""
Модуль разрешений для REST Framework.

Все классы разрешений определены в auth_utils.py для централизации.
Этот модуль предоставляет удобный импорт.
"""
from .auth_utils import (
    IsAdmin,
    IsModerator,
    IsAdminOrModerator,
    IsOwner,
    IsOwnerOrAdmin,
    IsOwnerOrReadOnly,
    IsNotBlocked,
    OwnerOrAdminPermissionMixin,
)

__all__ = [
    'IsAdmin',
    'IsModerator',
    'IsAdminOrModerator',
    'IsOwner',
    'IsOwnerOrAdmin',
    'IsOwnerOrReadOnly',
    'IsNotBlocked',
    'OwnerOrAdminPermissionMixin',
]
