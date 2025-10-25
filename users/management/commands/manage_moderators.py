from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from users.models import User


class Command(BaseCommand):
    help = 'Управление модераторами: назначение и снятие роли'

    def add_arguments(self, parser):
        parser.add_argument(
            'action',
            type=str,
            choices=['add', 'remove', 'list'],
            help='Действие: add (назначить), remove (снять), list (список)',
        )
        parser.add_argument(
            'username',
            nargs='?',
            type=str,
            help='Имя пользователя (не требуется для list)',
        )

    @transaction.atomic
    def handle(self, *args, **options):
        action = options.get('action')
        username = options.get('username')

        if action == 'list':
            # Список всех модераторов
            moderators = User.objects.filter(role=User.Role.MODERATOR)
            if moderators.exists():
                self.stdout.write(self.style.SUCCESS('=== Список модераторов ===\n'))
                for i, mod in enumerate(moderators, 1):
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'{i}. {mod.username} ({mod.get_full_name() or "—"})\n'
                            f'   Email: {mod.email}\n'
                            f'   Статус: {"Активен" if mod.is_active else "Неактивен"}'
                        )
                    )
            else:
                self.stdout.write(self.style.WARNING('Модераторов не найдено'))
            return

        if not username:
            raise CommandError('Укажите имя пользователя')

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            raise CommandError(f'Пользователь "{username}" не найден')

        if action == 'add':
            if user.role == User.Role.MODERATOR:
                self.stdout.write(self.style.WARNING(f'"{user.username}" уже модератор'))
                return

            user.role = User.Role.MODERATOR
            user.save()
            self.stdout.write(
                self.style.SUCCESS(
                    f'✓ "{user.username}" назначен модератором'
                )
            )

        elif action == 'remove':
            if user.role != User.Role.MODERATOR:
                self.stdout.write(self.style.WARNING(f'"{user.username}" не является модератором'))
                return

            user.role = User.Role.USER
            user.save()
            self.stdout.write(
                self.style.SUCCESS(
                    f'✓ Роль модератора снята с "{user.username}"'
                )
            )

