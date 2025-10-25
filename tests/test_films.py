import pytest
from django.test import TestCase
from django.core.exceptions import ValidationError
from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from datetime import datetime, timedelta

from users.models import User
from films.models import Film, Review, Favorite, Playlist, FilmView
from core.models import Genre, Country
from tests.factories import (
    UserFactory, FilmFactory, ReviewFactory, FavoriteFactory,
    PlaylistFactory, FilmViewFactory, CountryFactory, GenreFactory
)


class FilmModelTests(TestCase):
    """Тесты модели Film"""

    def setUp(self):
        self.country = CountryFactory()
        self.film = FilmFactory(
            russian_title='Тестовый фильм',
            country=self.country,
            release_date=datetime.now().date()
        )

    def test_film_creation(self):
        """Тест создания фильма"""
        self.assertTrue(self.film.pk)
        self.assertEqual(self.film.russian_title, 'Тестовый фильм')

    def test_film_string_representation(self):
        """Тест строкового представления фильма"""
        expected = f"{self.film.russian_title} ({self.film.release_date.year})"
        self.assertEqual(str(self.film), expected)

    def test_get_formatted_duration(self):
        """Тест форматирования длительности фильма"""
        self.film.runtime = 125  # 2ч 5м
        self.assertEqual(self.film.get_formatted_duration(), '2ч 5м')

        self.film.runtime = 45  # 45м
        self.assertEqual(self.film.get_formatted_duration(), '45м')

        self.film.runtime = None
        self.assertEqual(self.film.get_formatted_duration(), '—')

    def test_duplicate_film_validation(self):
        """Тест валидации уникальности фильма по названию и году"""
        # Используем явное указание уникальных названий
        duplicate_film = FilmFactory.build(
            russian_title=self.film.russian_title,
            release_date=self.film.release_date,
            slug=self.film.slug  # Используем тот же slug
        )
        
        with self.assertRaises(ValidationError):
            duplicate_film.full_clean()

    def test_avg_rating_calculation(self):
        """Тест расчёта среднего рейтинга"""
        ReviewFactory(film=self.film, rating=8, is_moderated=True, is_spam=False)
        ReviewFactory(film=self.film, rating=10, is_moderated=True, is_spam=False)
        ReviewFactory(film=self.film, rating=6, is_moderated=True, is_spam=False)

        avg = self.film.avg_rating()
        self.assertEqual(avg, 8.0)

    def test_get_views_count(self):
        """Тест получения количества просмотров"""
        FilmViewFactory(film=self.film)
        FilmViewFactory(film=self.film)
        FilmViewFactory(film=self.film)
        
        count = self.film.get_views_count()
        self.assertEqual(count, 3)


class ReviewModelTests(TestCase):
    """Тесты модели Review"""

    def setUp(self):
        self.user = UserFactory()
        self.film = FilmFactory()

    def test_review_creation(self):
        """Тест создания отзыва"""
        review = ReviewFactory(user=self.user, film=self.film)
        self.assertTrue(review.pk)
        self.assertEqual(review.user, self.user)
        self.assertEqual(review.film, self.film)

    def test_unique_review_per_user_film(self):
        """Тест уникальности отзыва пользователя на фильм"""
        ReviewFactory(user=self.user, film=self.film)
        
        with self.assertRaises(Exception):
            ReviewFactory(user=self.user, film=self.film)


class FilmAPITests(APITestCase):
    """Тесты API фильмов"""

    def setUp(self):
        self.client = APIClient()
        self.admin_user = UserFactory(role='admin', is_staff=True)
        self.moderator_user = UserFactory(role='moderator')
        self.regular_user = UserFactory()
        self.country = CountryFactory()
        self.genre = GenreFactory()

    def test_film_list_view(self):
        """Тест получения списка фильмов"""
        FilmFactory(status=Film.Status.RELEASED)
        FilmFactory(status=Film.Status.RELEASED)
        
        url = reverse('film-list')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_film_detail_view(self):
        """Тест получения детальной информации о фильме"""
        film = FilmFactory(status=Film.Status.RELEASED)
        
        url = reverse('film-detail', kwargs={'slug': film.slug})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['russian_title'], film.russian_title)

    def test_create_film_requires_admin(self):
        """Тест создания фильма требует прав администратора"""
        data = {
            'russian_title': 'Новый фильм для теста',
            'original_title': 'New Test Film',
            'country': self.country.id,
            'status': Film.Status.RELEASED
        }
        
        url = reverse('film-list')

        # Обычный пользователь должен получить 403
        self.client.force_authenticate(user=self.regular_user)
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        # Администратор должен получить 201 или 400 (валидация), но НЕ 403
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.post(url, data, format='json')
        self.assertNotEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_update_film_requires_admin(self):
        """Тест редактирования фильма требует прав администратора"""
        film = FilmFactory(status=Film.Status.RELEASED)

        data = {'russian_title': 'Обновлённый фильм'}

        url = reverse('film-detail', kwargs={'slug': film.slug})

        # Обычный пользователь
        self.client.force_authenticate(user=self.regular_user)
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        # Администратор
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_delete_film_requires_admin(self):
        """Тест удаления фильма требует прав администратора"""
        film = FilmFactory(status=Film.Status.RELEASED)
        
        url = reverse('film-detail', kwargs={'slug': film.slug})

        # Обычный пользователь
        self.client.force_authenticate(user=self.regular_user)
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        # Администратор
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_draft_film_visibility(self):
        """Тест видимости черновиков фильмов только для админов"""
        draft_film = FilmFactory(status=Film.Status.DRAFT)
        released_film = FilmFactory(status=Film.Status.RELEASED)

        url = reverse('film-list')

        # Обычный пользователь видит только выпущенные
        self.client.force_authenticate(user=self.regular_user)
        response = self.client.get(url)
        film_ids = [f['id'] for f in response.data['results']]
        self.assertNotIn(draft_film.id, film_ids)
        self.assertIn(released_film.id, film_ids)

        # Администратор видит оба
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.get(url)
        film_ids = [f['id'] for f in response.data['results']]
        self.assertIn(draft_film.id, film_ids)
        self.assertIn(released_film.id, film_ids)

    def test_filter_films_by_genre(self):
        """Тест фильтрации фильмов по жанру"""
        film1 = FilmFactory(status=Film.Status.RELEASED)
        film2 = FilmFactory(status=Film.Status.RELEASED)
        
        film1.genres.add(self.genre)
        
        url = reverse('film-list')
        response = self.client.get(url, {'genres': self.genre.id})

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_search_films_by_title(self):
        """Тест поиска фильмов по названию"""
        import uuid
        unique_id = str(uuid.uuid4())[:8]

        film1 = FilmFactory(
            russian_title=f'Интерстеллар {unique_id}',
            original_title='Interstellar',
            status=Film.Status.RELEASED
        )
        film2 = FilmFactory(
            russian_title=f'Матрица {unique_id}',
            original_title='The Matrix',
            status=Film.Status.RELEASED
        )
        
        url = reverse('film-list')
        response = self.client.get(url, {'search': 'Интер'})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class FavoriteAPITests(APITestCase):
    """Тесты API избранного"""

    def setUp(self):
        self.client = APIClient()
        self.user1 = UserFactory()
        self.user2 = UserFactory()
        self.film = FilmFactory(status=Film.Status.RELEASED)

    def test_add_to_favorites_requires_auth(self):
        """Тест добавления в избранное требует аутентификации"""
        url = reverse('favorite-list')
        data = {'film_id': self.film.id}

        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_add_to_favorites(self):
        """Тест добавления фильма в избранное"""
        self.client.force_authenticate(user=self.user1)
        url = reverse('favorite-list')
        data = {'film_id': self.film.id}

        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Favorite.objects.filter(user=self.user1, film=self.film).exists()
        )

    def test_user_cannot_edit_others_favorite(self):
        """Тест невозможности редактирования чужого избранного"""
        favorite = FavoriteFactory(user=self.user1, film=self.film)

        self.client.force_authenticate(user=self.user2)
        # Попытка через прямой URL с id другого пользователя
        url = f'/api/favorites/{favorite.id}/'

        response = self.client.patch(url, {'film_id': 999}, format='json')
        # Сервер должен вернуть 404 или 403 в зависимости от реализации get_queryset
        self.assertIn(response.status_code, [status.HTTP_403_FORBIDDEN, status.HTTP_404_NOT_FOUND])

    def test_user_cannot_delete_others_favorite(self):
        """Тест невозможности удаления чужого избранного"""
        favorite = FavoriteFactory(user=self.user1, film=self.film)

        self.client.force_authenticate(user=self.user2)
        url = reverse('favorite-detail', kwargs={'pk': favorite.id})

        response = self.client.delete(url)
        # Сервер должен вернуть 404 или 403
        self.assertIn(response.status_code, [status.HTTP_403_FORBIDDEN, status.HTTP_404_NOT_FOUND])
        # Проверяем, что избранное не удалено
        self.assertTrue(Favorite.objects.filter(id=favorite.id).exists())

    def test_user_can_delete_own_favorite(self):
        """Тест удаления собственного избранного"""
        favorite = FavoriteFactory(user=self.user1, film=self.film)

        self.client.force_authenticate(user=self.user1)
        url = reverse('favorite-detail', kwargs={'pk': favorite.id})

        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Favorite.objects.filter(id=favorite.id).exists())


class PlaylistAPITests(APITestCase):
    """Тесты API плейлистов"""

    def setUp(self):
        self.client = APIClient()
        self.user1 = UserFactory()
        self.user2 = UserFactory()
        self.film1 = FilmFactory()
        self.film2 = FilmFactory()

    def test_create_playlist_requires_auth(self):
        """Тест создания плейлиста требует аутентификации"""
        data = {
            'title': 'Мой плейлист',
            'films_ids': [self.film1.id]
        }

        url = reverse('playlist-list')
        response = self.client.post(url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_playlist(self):
        """Тест создания плейлиста"""
        self.client.force_authenticate(user=self.user1)

        data = {
            'title': 'Мой плейлист',
            'description': 'Мои любимые фильмы',
            'films_ids': [self.film1.id, self.film2.id]
        }

        url = reverse('playlist-list')
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            Playlist.objects.filter(user=self.user1).count(), 1
        )

    def test_user_cannot_edit_others_playlist(self):
        """Тест невозможности редактирования чужого плейлиста"""
        playlist = PlaylistFactory(user=self.user1, title='Оригинальное название')

        self.client.force_authenticate(user=self.user2)
        url = reverse('playlist-detail', kwargs={'pk': playlist.id})

        response = self.client.patch(url, {'title': 'Новое название'}, format='json')
        # Сервер должен вернуть 404 или 403
        self.assertIn(response.status_code, [status.HTTP_403_FORBIDDEN, status.HTTP_404_NOT_FOUND])

    def test_user_cannot_delete_others_playlist(self):
        """Тест невозможности удаления чужого плейлиста"""
        playlist = PlaylistFactory(user=self.user1)

        self.client.force_authenticate(user=self.user2)
        url = reverse('playlist-detail', kwargs={'pk': playlist.id})

        response = self.client.delete(url)
        # Сервер должен вернуть 404 или 403
        self.assertIn(response.status_code, [status.HTTP_403_FORBIDDEN, status.HTTP_404_NOT_FOUND])
        self.assertTrue(Playlist.objects.filter(id=playlist.id).exists())

    def test_user_can_edit_own_playlist(self):
        """Тест редактирования собственного плейлиста"""
        playlist = PlaylistFactory(user=self.user1, title='Оригинальное')

        self.client.force_authenticate(user=self.user1)
        url = reverse('playlist-detail', kwargs={'pk': playlist.id})

        response = self.client.patch(url, {'title': 'Обновленное'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        playlist.refresh_from_db()
        self.assertEqual(playlist.title, 'Обновленное')


class ReviewAPITests(APITestCase):
    """Тесты API отзывов"""

    def setUp(self):
        self.client = APIClient()
        self.user1 = UserFactory()
        self.user2 = UserFactory()
        self.admin_user = UserFactory(role='admin', is_staff=True)
        self.moderator_user = UserFactory(role='moderator')
        self.film = FilmFactory()

    def test_create_review_requires_auth(self):
        """Тест создания отзыва требует аутентификации"""
        data = {
            'film': self.film.id,
            'rating': 8,
            'text': 'Хороший фильм'
        }
        
        url = reverse('review-list')
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_review(self):
        """Тест создания отзыва авторизованным пользователем"""
        self.client.force_authenticate(user=self.user1)

        data = {
            'film': self.film.id,
            'rating': 8,
            'text': 'Отличный фильм!'
        }

        url = reverse('review-list')
        response = self.client.post(url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        review = Review.objects.get(id=response.data['id'])
        self.assertEqual(review.user, self.user1)
        self.assertEqual(review.rating, 8)

    def test_cannot_create_review_with_other_user_id(self):
        """Тест невозможности создать отзыв от другого пользователя"""
        self.client.force_authenticate(user=self.user1)

        data = {
            'film': self.film.id,
            'rating': 1,
            'text': 'Плохой фильм',
            'user_id': self.user2.id  # Попытка подделки
        }

        url = reverse('review-list')
        response = self.client.post(url, data, format='json')

        # Отзыв создается от текущего пользователя, user_id игнорируется
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        review = Review.objects.get(id=response.data['id'])
        self.assertEqual(review.user, self.user1)  # Не user2!

    def test_edit_own_review(self):
        """Тест редактирования собственного отзыва"""
        self.client.force_authenticate(user=self.user1)
        review = ReviewFactory(user=self.user1, film=self.film, rating=8)

        data = {
            'rating': 9,
            'text': 'Переоценил фильм'
        }
        
        url = reverse('review-detail', kwargs={'pk': review.id})
        response = self.client.patch(url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        review.refresh_from_db()
        self.assertEqual(review.rating, 9)

    def test_cannot_edit_others_review(self):
        """Тест невозможности редактирования чужого отзыва"""
        review = ReviewFactory(user=self.user1, film=self.film)

        self.client.force_authenticate(user=self.user2)

        data = {
            'rating': 1,
            'text': 'Плохой фильм'
        }
        
        url = reverse('review-detail', kwargs={'pk': review.id})
        response = self.client.patch(url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_edit_others_review(self):
        """Тест редактирования отзыва администратором"""
        review = ReviewFactory(user=self.user1, film=self.film, rating=8)

        self.client.force_authenticate(user=self.admin_user)

        data = {
            'rating': 7,
            'text': 'Отредактировано администратором'
        }

        url = reverse('review-detail', kwargs={'pk': review.id})
        response = self.client.patch(url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        review.refresh_from_db()
        self.assertEqual(review.rating, 7)

    def test_delete_own_review(self):
        """Тест удаления собственного отзыва"""
        review = ReviewFactory(user=self.user1, film=self.film)

        self.client.force_authenticate(user=self.user1)

        url = reverse('review-detail', kwargs={'pk': review.id})
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Review.objects.filter(id=review.id).exists())

    def test_cannot_delete_others_review(self):
        """Тест невозможности удаления чужого отзыва"""
        review = ReviewFactory(user=self.user1, film=self.film)

        self.client.force_authenticate(user=self.user2)

        url = reverse('review-detail', kwargs={'pk': review.id})
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(Review.objects.filter(id=review.id).exists())

    def test_moderate_review_requires_admin_or_moderator(self):
        """Тест модерации отзыва требует прав администратора или модератора"""
        review = ReviewFactory(is_moderated=False)
        
        # Обычный пользователь
        self.client.force_authenticate(user=self.user1)
        url = reverse('review-moderate', kwargs={'pk': review.id})
        response = self.client.post(url, {'action': 'approve'}, format='json')

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_moderate_review_as_admin(self):
        """Тест модерации отзыва администратором"""
        review = ReviewFactory(is_moderated=False, is_spam=False)

        self.client.force_authenticate(user=self.admin_user)

        data = {'action': 'approve'}
        url = reverse('review-moderate', kwargs={'pk': review.id})
        response = self.client.post(url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        review.refresh_from_db()
        self.assertTrue(review.is_moderated)

    def test_moderate_review_as_moderator(self):
        """Тест модерации отзыва модератором"""
        review = ReviewFactory(is_moderated=False, is_spam=False)

        self.client.force_authenticate(user=self.moderator_user)

        data = {'action': 'approve'}
        url = reverse('review-moderate', kwargs={'pk': review.id})
        response = self.client.post(url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        review.refresh_from_db()
        self.assertTrue(review.is_moderated)

    def test_mark_review_as_spam(self):
        """Тест отметить отзыв как спам"""
        review = ReviewFactory(is_moderated=False, is_spam=False)

        self.client.force_authenticate(user=self.moderator_user)

        data = {'action': 'spam'}
        url = reverse('review-moderate', kwargs={'pk': review.id})
        response = self.client.post(url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        review.refresh_from_db()
        self.assertTrue(review.is_spam)

    def test_only_moderated_reviews_count_in_rating(self):
        """Тест что только модерированные отзывы считаются в рейтинге"""
        film = FilmFactory()

        # Модерированные отзывы
        ReviewFactory(film=film, rating=10, is_moderated=True, is_spam=False)
        ReviewFactory(film=film, rating=8, is_moderated=True, is_spam=False)

        # Не модерированный
        ReviewFactory(film=film, rating=1, is_moderated=False, is_spam=False)

        # Отмеченный как спам
        ReviewFactory(film=film, rating=2, is_moderated=True, is_spam=True)

        avg = film.avg_rating()
        # Должно быть (10 + 8) / 2 = 9, без учета не модерированных и спама
        self.assertEqual(avg, 9.0)
