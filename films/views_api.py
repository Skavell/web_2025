from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.authtoken.models import Token
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Avg, Count, Q
from django.core.exceptions import ValidationError

from .models import Film, Review, Favorite, Playlist, FilmView
from .serializers import (
    FilmListSerializer, FilmDetailSerializer, ReviewSerializer,
    FavoriteSerializer, PlaylistSerializer, FilmViewSerializer, AuthTokenSerializer
)
from .filters import FilmFilterSet
from .auth_utils import (
    is_admin, is_moderator, IsAdminOrModerator, get_user_role_info
)


class ObtainAuthToken(APIView):
    """
    API view для получения токена аутентификации.

    Используется для авторизации пользователя (включая администраторов) через username и password.

    Пример запроса:
    POST /api/v1/auth/login/
    {
        "username": "admin",
        "password": "password123"
    }

    Ответ:
    {
        "token": "9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b",
        "user_id": 1,
        "username": "admin",
        "is_admin": true
    }
    """
    permission_classes = [AllowAny]
    serializer_class = AuthTokenSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token, created = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'user_id': user.id,
            'username': user.username,
            'email': user.email,
            'is_admin': user.is_staff or user.is_superuser,
            'first_name': user.first_name,
            'last_name': user.last_name,
        })


class UserAuthInfoView(APIView):
    """
    API view для получения информации о текущем аутентифицированном пользователе.

    Пример запроса:
    GET /api/v1/auth/me/
    Headers:
        Authorization: Token 9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        return Response({
            'user_id': user.id,
            'username': user.username,
            'email': user.email,
            'is_admin': user.is_staff or user.is_superuser,
            'is_moderator': user.groups.filter(name='Модераторы').exists(),
            'first_name': user.first_name,
            'last_name': user.last_name,
            'avatar': user.avatar.url if user.avatar else None,
            'bio': user.bio,
        })


class FilmViewSet(viewsets.ModelViewSet):
    """ViewSet для управления фильмами"""
    queryset = Film.objects.all()
    serializer_class = FilmListSerializer
    lookup_field = 'slug'
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = FilmFilterSet
    search_fields = ['russian_title', 'original_title', 'synopsis']
    ordering_fields = ['release_date', 'russian_title', 'created_at']
    ordering = ['-release_date']
    permission_classes = [AllowAny]

    def get_queryset(self):
        """Оптимизированный queryset с select_related и prefetch_related"""
        queryset = Film.objects.select_related(
            'country'
        ).prefetch_related(
            'genres',
            'reviews',
            'views'
        )
        
        # Добавляем аннотации для рейтинга и просмотров
        # Рейтинг считается только из проверенных отзывов, которые не помечены как спам
        queryset = queryset.annotate(
            avg_rating_annotated=Avg(
                'reviews__rating',
                filter=Q(reviews__is_moderated=True, reviews__is_spam=False)
            ),
            views_count_annotated=Count('views', distinct=True)
        )
        
        # Фильтруем только опубликованные фильмы для обычных пользователей
        if not is_admin(self.request.user):
            queryset = queryset.filter(status=Film.Status.RELEASED)
        
        return queryset

    def get_serializer_class(self):
        """Выбор сериализатора в зависимости от действия"""
        if self.action == 'retrieve':
            return FilmDetailSerializer
        return FilmListSerializer

    def get_serializer_context(self):
        """Передача контекста в сериализатор"""
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

    def _check_admin_permission(self):
        """Проверить права администратора"""
        if not is_admin(self.request.user):
            return Response(
                {'detail': 'Только администраторы могут выполнить это действие.'},
                status=status.HTTP_403_FORBIDDEN
            )
        return None

    def create(self, request, *args, **kwargs):
        """Создание фильма - только для администраторов"""
        perm_error = self._check_admin_permission()
        if perm_error:
            return perm_error

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            film = serializer.save()
            film.full_clean()
        except ValidationError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        """Редактирование фильма - только для администраторов"""
        perm_error = self._check_admin_permission()
        if perm_error:
            return perm_error

        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        """Удаление фильма - только для администраторов"""
        perm_error = self._check_admin_permission()
        if perm_error:
            return perm_error

        return super().destroy(request, *args, **kwargs)

    @action(detail=True, methods=['post'])
    def add_to_favorites(self, request, slug=None):
        """Добавить фильм в избранное"""
        if not request.user.is_authenticated:
            return Response(
                {'detail': 'Требуется аутентификация.'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        film = self.get_object()
        favorite, created = Favorite.objects.get_or_create(
            user=request.user,
            film=film
        )
        
        if created:
            return Response(
                {'detail': 'Фильм добавлен в избранное.'},
                status=status.HTTP_201_CREATED
            )
        return Response(
            {'detail': 'Фильм уже в избранном.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    @action(detail=True, methods=['delete'])
    def remove_from_favorites(self, request, slug=None):
        """Удалить фильм из избранного"""
        if not request.user.is_authenticated:
            return Response(
                {'detail': 'Требуется аутентификация.'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        film = self.get_object()
        favorite = Favorite.objects.filter(
            user=request.user,
            film=film
        ).first()
        
        if favorite:
            favorite.delete()
            return Response(
                {'detail': 'Фильм удалён из избранного.'},
                status=status.HTTP_204_NO_CONTENT
            )
        return Response(
            {'detail': 'Фильм не в избранном.'},
            status=status.HTTP_404_NOT_FOUND
        )

    @action(detail=True, methods=['get'])
    def reviews(self, request, slug=None):
        """Получить отзывы о фильме"""
        film = self.get_object()
        reviews = film.reviews.filter(is_moderated=True, is_spam=False).select_related('user')
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def add_review(self, request, slug=None):
        """Оставить отзыв на фильм"""
        if not request.user.is_authenticated:
            return Response(
                {'detail': 'Требуется аутентификация.'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        film = self.get_object()

        # Проверяем, есть ли уже отзыв от пользователя
        existing_review = Review.objects.filter(
            user=request.user,
            film=film
        ).first()

        if existing_review:
            return Response(
                {'detail': 'Вы уже оставили отзыв на этот фильм.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        data = request.data.copy()
        data['user_id'] = request.user.id
        data['film'] = film.id
        
        serializer = ReviewSerializer(data=data)
        if serializer.is_valid():
            try:
                review = serializer.save()
                review.full_clean()
                review.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            except ValidationError as e:
                return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    def record_view(self, request, slug=None):
        """Записать просмотр фильма"""
        if not request.user.is_authenticated:
            return Response(
                {'detail': 'Требуется аутентификация.'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        film = self.get_object()
        duration_watched = request.data.get('duration_watched')
        
        view, created = FilmView.objects.get_or_create(
            user=request.user,
            film=film
        )
        
        if duration_watched:
            view.duration_watched = int(duration_watched)
            view.save()
        
        serializer = FilmViewSerializer(view)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ReviewViewSet(viewsets.ModelViewSet):
    """ViewSet для управления отзывами"""
    queryset = Review.objects.select_related('user', 'film')
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Оптимизированный queryset"""
        return Review.objects.select_related(
            'user', 'film'
        ).order_by('-created_at')

    def perform_create(self, serializer):
        """Создание отзыва"""
        serializer.save(user=self.request.user)

    def _check_owner_or_admin(self, review):
        """Проверить, является ли пользователь автором или админом"""
        if self.request.user != review.user and not is_admin(self.request.user):
            return Response(
                {'detail': 'Вы не имеете прав на это действие.'},
                status=status.HTTP_403_FORBIDDEN
            )
        return None

    def update(self, request, *args, **kwargs):
        """Редактирование отзыва - только автор или администратор"""
        review = self.get_object()
        perm_error = self._check_owner_or_admin(review)
        if perm_error:
            return perm_error

        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        """Удаление отзыва - только автор или администратор"""
        review = self.get_object()
        perm_error = self._check_owner_or_admin(review)
        if perm_error:
            return perm_error

        return super().destroy(request, *args, **kwargs)

    @action(detail=True, methods=['post'], permission_classes=[IsAdminOrModerator])
    def moderate(self, request, pk=None):
        """Модерировать отзыв - только администратор или модератор"""
        review = self.get_object()
        action_type = request.data.get('action')  # 'approve' или 'spam'

        if action_type == 'approve':
            review.is_moderated = True
            review.is_spam = False
            review.save()
            return Response(
                {'detail': 'Отзыв одобрен.'},
                status=status.HTTP_200_OK
            )
        elif action_type == 'spam':
            review.is_spam = True
            review.save()
            return Response(
                {'detail': 'Отзыв отмечен как спам.'},
                status=status.HTTP_200_OK
            )

        return Response(
            {'detail': 'Неверное действие.'},
            status=status.HTTP_400_BAD_REQUEST
        )


class FavoriteViewSet(viewsets.ModelViewSet):
    """ViewSet для управления избранным"""
    serializer_class = FavoriteSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Получить избранное текущего пользователя"""
        return Favorite.objects.filter(
            user=self.request.user
        ).select_related('film').prefetch_related('film__genres')

    def perform_create(self, serializer):
        """Создание записи об избранном"""
        serializer.save(user=self.request.user)

    def _check_owner(self, favorite):
        """Проверить, является ли пользователь владельцем"""
        if favorite.user != self.request.user:
            return Response(
                {'detail': 'Вы не можете редактировать чужое избранное.'},
                status=status.HTTP_403_FORBIDDEN
            )
        return None

    def update(self, request, *args, **kwargs):
        """Обновление избранного - только владелец"""
        favorite = self.get_object()
        perm_error = self._check_owner(favorite)
        if perm_error:
            return perm_error
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        """Удаление избранного - только владелец"""
        favorite = self.get_object()
        perm_error = self._check_owner(favorite)
        if perm_error:
            return perm_error
        return super().destroy(request, *args, **kwargs)


class PlaylistViewSet(viewsets.ModelViewSet):
    """ViewSet для управления плейлистами"""
    serializer_class = PlaylistSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Получить плейлисты текущего пользователя"""
        return Playlist.objects.filter(
            user=self.request.user
        ).prefetch_related('films')

    def perform_create(self, serializer):
        """Создание плейлиста"""
        serializer.save(user=self.request.user)

    def _check_owner(self, playlist):
        """Проверить, является ли пользователь владельцем"""
        if playlist.user != self.request.user:
            return Response(
                {'detail': 'Вы не можете редактировать чужой плейлист.'},
                status=status.HTTP_403_FORBIDDEN
            )
        return None

    def update(self, request, *args, **kwargs):
        """Обновление плейлиста - только владелец"""
        playlist = self.get_object()
        perm_error = self._check_owner(playlist)
        if perm_error:
            return perm_error
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        """Удаление плейлиста - только владелец"""
        playlist = self.get_object()
        perm_error = self._check_owner(playlist)
        if perm_error:
            return perm_error
        return super().destroy(request, *args, **kwargs)
