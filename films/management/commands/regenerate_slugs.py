from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from films.models import Film, generate_unique_slug


class Command(BaseCommand):
    help = 'Перегенерирует slug для всех фильмов или указанного фильма'

    def add_arguments(self, parser):
        parser.add_argument(
            '--film-id',
            type=int,
            help='ID конкретного фильма для перегенерации слага',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Показать, что будет изменено, без сохранения изменений',
        )

    @transaction.atomic
    def handle(self, *args, **options):
        film_id = options.get('film_id')
        dry_run = options.get('dry_run')

        if film_id:
            # Перегенерирование слага для конкретного фильма
            try:
                film = Film.objects.get(pk=film_id)
                old_slug = film.slug
                new_slug = generate_unique_slug(film.russian_title, exclude_id=film.pk)
                
                if dry_run:
                    self.stdout.write(
                        self.style.WARNING(
                            f'[DRY RUN] Фильм ID {film_id}: "{film.russian_title}"\n'
                            f'  Старый слаг: {old_slug}\n'
                            f'  Новый слаг: {new_slug}'
                        )
                    )
                else:
                    film.slug = new_slug
                    film.save(update_fields=['slug'])
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'✓ Фильм ID {film_id}: "{film.russian_title}"\n'
                            f'  {old_slug} → {new_slug}'
                        )
                    )
            except Film.DoesNotExist:
                raise CommandError(f'Фильм с ID {film_id} не найден')
        else:
            # Перегенерирование слага для всех фильмов
            films = Film.objects.all()
            total = films.count()
            
            if total == 0:
                self.stdout.write(self.style.WARNING('Нет фильмов для обработки'))
                return

            self.stdout.write(f'Обработка {total} фильмов...\n')

            changes = []
            for i, film in enumerate(films, 1):
                old_slug = film.slug
                new_slug = generate_unique_slug(film.russian_title, exclude_id=film.pk)
                
                if old_slug != new_slug:
                    changes.append({
                        'film': film,
                        'old_slug': old_slug,
                        'new_slug': new_slug,
                    })
                    status = '✓ ИЗМЕНИТСЯ'
                    color = self.style.WARNING
                else:
                    status = '— БЕЗ ИЗМЕНЕНИЙ'
                    color = self.style.SUCCESS

                self.stdout.write(
                    color(
                        f'{i}/{total} [{status}] "{film.russian_title}"\n'
                        f'         {old_slug} → {new_slug}'
                    )
                )

            if dry_run:
                self.stdout.write(
                    self.style.WARNING(
                        f'\n[DRY RUN] Всего будет изменено: {len(changes)} фильмов'
                    )
                )
            else:
                if changes:
                    for change in changes:
                        change['film'].slug = change['new_slug']
                        change['film'].save(update_fields=['slug'])
                    
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'\n✓ Успешно обновлено: {len(changes)} фильмов из {total}'
                        )
                    )
                else:
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'\n✓ Все {total} фильмов уже имеют правильные слаги'
                        )
                    )

