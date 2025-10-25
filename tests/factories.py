import factory
from django.utils.text import slugify
from django.contrib.auth.models import Group
import uuid
from users.models import User
from films.models import Film, Review, Favorite, Playlist, FilmView
from core.models import Genre, Country


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    username = factory.Sequence(lambda n: f'user{n}')
    email = factory.Sequence(lambda n: f'user{n}@test.com')
    first_name = factory.Faker('first_name')
    last_name = factory.Faker('last_name')
    is_active = True

    @classmethod
    def _create(cls, model_class, *args, **kwargs):
        """Переопределяем создание для добавления групп"""
        role = kwargs.pop('role', None)
        obj = model_class(*args, **kwargs)
        obj.save()

        # Добавляем роль если указана
        if role == 'admin':
            admin_group, _ = Group.objects.get_or_create(name='Администраторы')
            obj.groups.add(admin_group)
        elif role == 'moderator':
            moderator_group, _ = Group.objects.get_or_create(name='Модераторы')
            obj.groups.add(moderator_group)

        return obj


class CountryFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Country

    name = factory.Faker('country')
    iso_code = factory.Faker('country_code')


class GenreFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Genre

    name = factory.Sequence(lambda n: f'Genre {n}')
    slug = factory.LazyAttribute(lambda o: slugify(o.name))


class FilmFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Film

    russian_title = factory.LazyFunction(lambda: f'Фильм {uuid.uuid4().hex[:12]}')
    original_title = factory.LazyFunction(lambda: f'Film {uuid.uuid4().hex[:12]}')
    slug = factory.LazyFunction(lambda: f'film-{uuid.uuid4().hex[:8]}')
    synopsis = factory.Faker('text')
    release_date = factory.Faker('date_object')
    runtime = factory.Faker('random_int', min=60, max=180)
    language = 'Russian'
    country = factory.SubFactory(CountryFactory)
    age_rating = '12+'
    status = Film.Status.RELEASED
    trailer_url = factory.Faker('url')

    @factory.post_generation
    def genres(obj, create, extracted, **kwargs):
        if not create:
            return
        if extracted:
            for genre in extracted:
                obj.genres.add(genre)
        else:
            obj.genres.add(GenreFactory())


class ReviewFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Review

    film = factory.SubFactory(FilmFactory)
    user = factory.SubFactory(UserFactory)
    rating = factory.Faker('random_int', min=1, max=10)
    text = factory.Faker('text')
    is_moderated = True


class FavoriteFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Favorite

    user = factory.SubFactory(UserFactory)
    film = factory.SubFactory(FilmFactory)


class PlaylistFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Playlist

    user = factory.SubFactory(UserFactory)
    title = factory.Sequence(lambda n: f'Playlist {n}')
    description = factory.Faker('text')

    @factory.post_generation
    def films(obj, create, extracted, **kwargs):
        if not create:
            return
        if extracted:
            for film in extracted:
                obj.films.add(film)
        else:
            obj.films.add(FilmFactory())


class FilmViewFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = FilmView

    user = factory.SubFactory(UserFactory)
    film = factory.SubFactory(FilmFactory)
    duration_watched = factory.Faker('random_int', min=0, max=180)
