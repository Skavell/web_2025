from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import Genre, Country, Role
from people.models import Person
from films.models import Film, FilmPerson, Review, Favorite
from users.models import User


class Command(BaseCommand):
    help = 'Populate demo data for kinoteka'


    def handle(self, *args, **options):
        # Genres
        genres = ['Драма', 'Комедия', 'Триллер', 'Ужасы', 'Фантастика', 'Боевик', 'Мелодрама', 'Документальный', 'Анимация', 'Приключения']
        for g in genres:
            Genre.objects.get_or_create(name=g, slug=g.lower())
        # Countries
        countries = ['Россия', 'США', 'Великобритания', 'Франция', 'Германия', 'Япония', 'Китай', 'Индия', 'Канада', 'Италия']
        for c in countries:
            Country.objects.get_or_create(name=c)
        # Roles
        for r in ['Актёр', 'Режиссёр', 'Продюсер', 'Сценарист']:
            Role.objects.get_or_create(name=r)
        # Users
        for i in range(1, 12):
            User.objects.get_or_create(username=f'user{i}', defaults={'email': f'user{i}@example.com'})
        # Persons
        for i in range(1, 12):
            Person.objects.get_or_create(full_name=f'Персона {i}', slug=f'person-{i}')
        # Films
        import random
        all_genres = list(Genre.objects.all())
        all_countries = list(Country.objects.all())
        for i in range(1, 16):
            f, created = Film.objects.get_or_create(russian_title=f'Фильм {i}', slug=f'film-{i}', defaults={
            'release_date': timezone.now().date() - timezone.timedelta(days=random.randint(-50, 400)),
            'status': Film.Status.RELEASED if random.random() > 0.2 else Film.Status.DRAFT,
            'country': random.choice(all_countries),
            })
            # add genres
            f.genres.add(*random.sample(all_genres, k=2))
        # FilmPerson and Reviews
        users = list(User.objects.all())
        films = list(Film.objects.all())
        persons = list(Person.objects.all())
        roles = list(Role.objects.all())
        for f in films:
            # attach 3 persons
            for idx in range(3):
                FilmPerson.objects.get_or_create(film=f, person=random.choice(persons), role=random.choice(roles), character_name=f'Персонаж {idx+1}')
            # add reviews
            for _ in range(random.randint(0, 8)):
                Review.objects.create(film=f, user=random.choice(users), rating=random.randint(1, 10), text='Пример рецензии', is_moderated=True)
        self.stdout.write(self.style.SUCCESS('Demo data populated'))