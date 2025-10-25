from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from .auth_utils import (
    is_admin_or_moderator, is_owner_or_admin, is_owner,
    OwnerOrAdminPermissionMixin
)


class AdminOrModeratorMixin(LoginRequiredMixin):
    """
    Миксин для защиты представлений, доступных только админам и модераторам.

    Используется с CBV для автоматической проверки прав в dispatch().

    Пример:
        class SomeView(AdminOrModeratorMixin, ListView):
            pass
    """
    
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()

        if not is_admin_or_moderator(request.user):
            raise PermissionDenied(
                "Доступ запрещён. Требуются права администратора или модератора."
            )
        return super(LoginRequiredMixin, self).dispatch(request, *args, **kwargs)


class OwnerOrAdminMixin(OwnerOrAdminPermissionMixin):
    """
    Миксин для проверки прав владельца объекта или администратора в CBV.

    Предполагает, что объект имеет поле 'user'.

    Используется в методе get_object():
        def get_object(self):
            obj = super().get_object()
            self.check_object_permission(self.request.user, obj)
            return obj
    """
    pass
