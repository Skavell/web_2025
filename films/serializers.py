from rest_framework import serializers
from .models import Film, Review, Favorite, Playlist, FilmView
from core.models import Genre, Country
from users.models import User
from .utils import validate_review_content, MIN_REVIEW_LENGTH
from django.contrib.auth import authenticate


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ['id', 'name', 'slug']


class CountrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = ['id', 'name', 'iso_code']


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'avatar']


class ReviewSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Review
        fields = ['id', 'user', 'film', 'rating', 'text', 'created_at', 'is_moderated']
        read_only_fields = ['created_at', 'is_moderated', 'user']

    def validate_text(self, value):
        """Валидация текста отзыва на запрещённые слова"""
        if value:
            if len(value) < MIN_REVIEW_LENGTH:
                raise serializers.ValidationError(
                    f'Отзыв должен содержать минимум {MIN_REVIEW_LENGTH} символов.'
                )
            try:
                validate_review_content(value)
            except ValueError as e:
                raise serializers.ValidationError(str(e))
        return value


class FilmListSerializer(serializers.ModelSerializer):
    """Сериализатор для списка фильмов с аннотациями"""
    avg_rating = serializers.SerializerMethodField()
    views_count = serializers.SerializerMethodField()
    formatted_duration = serializers.SerializerMethodField()
    genres = GenreSerializer(many=True, read_only=True)
    country = CountrySerializer(read_only=True)
    
    class Meta:
        model = Film
        fields = [
            'id', 'russian_title', 'original_title', 'slug', 'release_date',
            'runtime', 'formatted_duration', 'age_rating', 'status', 'poster',
            'genres', 'country', 'avg_rating', 'views_count', 'created_at'
        ]

    def get_avg_rating(self, obj):
        """Получить средний рейтинг фильма через контекст или вычислить"""
        # Проверяем, был ли рейтинг вычислен в представлении через аннотацию
        if hasattr(obj, 'avg_rating_annotated'):
            return obj.avg_rating_annotated
        return obj.avg_rating()

    def get_views_count(self, obj):
        """Получить количество просмотров через контекст или вычислить"""
        if hasattr(obj, 'views_count_annotated'):
            return obj.views_count_annotated
        return obj.get_views_count()

    def get_formatted_duration(self, obj):
        """Получить отформатированную длительность"""
        return obj.get_formatted_duration()


class FilmDetailSerializer(serializers.ModelSerializer):
    """Детальный сериализатор фильма"""
    avg_rating = serializers.SerializerMethodField()
    views_count = serializers.SerializerMethodField()
    formatted_duration = serializers.SerializerMethodField()
    genres = GenreSerializer(many=True, read_only=True)
    country = CountrySerializer(read_only=True)
    reviews = ReviewSerializer(many=True, read_only=True)
    reviews_count = serializers.SerializerMethodField()
    is_favorite = serializers.SerializerMethodField()
    user_rating = serializers.SerializerMethodField()

    class Meta:
        model = Film
        fields = [
            'id', 'russian_title', 'original_title', 'slug', 'synopsis',
            'release_date', 'runtime', 'formatted_duration', 'language',
            'age_rating', 'status', 'poster', 'trailer_url', 'genres',
            'country', 'avg_rating', 'views_count', 'reviews_count',
            'reviews', 'is_favorite', 'user_rating', 'created_at', 'updated_at'
        ]

    def get_avg_rating(self, obj):
        """Получить средний рейтинг"""
        if hasattr(obj, 'avg_rating_annotated'):
            return obj.avg_rating_annotated
        return obj.avg_rating()

    def get_views_count(self, obj):
        """Получить количество просмотров"""
        if hasattr(obj, 'views_count_annotated'):
            return obj.views_count_annotated
        return obj.get_views_count()

    def get_formatted_duration(self, obj):
        """Получить отформатированную длительность"""
        return obj.get_formatted_duration()

    def get_reviews_count(self, obj):
        """Получить количество модерированных отзывов"""
        return obj.reviews.filter(is_moderated=True).count()

    def get_is_favorite(self, obj):
        """Проверить, в ли фильм в избранном у текущего пользователя"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return Favorite.objects.filter(
                user=request.user,
                film=obj
            ).exists()
        return False

    def get_user_rating(self, obj):
        """Получить оценку текущего пользователя за этот фильм"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            review = Review.objects.filter(
                user=request.user,
                film=obj
            ).first()
            return review.rating if review else None
        return None


class FavoriteSerializer(serializers.ModelSerializer):
    film = FilmListSerializer(read_only=True)
    film_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = Favorite
        fields = ['id', 'film', 'film_id', 'created_at']

    def validate_film_id(self, value):
        """Проверить, что фильм существует"""
        if not Film.objects.filter(id=value).exists():
            raise serializers.ValidationError('Фильм не найден.')
        return value


class PlaylistSerializer(serializers.ModelSerializer):
    films = FilmListSerializer(many=True, read_only=True)
    films_ids = serializers.PrimaryKeyRelatedField(
        queryset=Film.objects.all(),
        many=True,
        write_only=True,
        source='films'
    )
    films_count = serializers.SerializerMethodField()

    class Meta:
        model = Playlist
        fields = [
            'id', 'title', 'description', 'films', 'films_ids',
            'films_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']

    def get_films_count(self, obj):
        """Получить количество фильмов в плейлисте"""
        return obj.films.count()


class FilmViewSerializer(serializers.ModelSerializer):
    film = FilmListSerializer(read_only=True)
    film_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = FilmView
        fields = ['id', 'film', 'film_id', 'watched_at', 'duration_watched']

    def validate_film_id(self, value):
        """Проверить, что фильм существует"""
        if not Film.objects.filter(id=value).exists():
            raise serializers.ValidationError('Фильм не найден.')
        return value


class UserDetailSerializer(serializers.ModelSerializer):
    playlists = PlaylistSerializer(many=True, read_only=True)
    favorite_films_count = serializers.SerializerMethodField()
    reviews_count = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'avatar', 'bio', 'role', 'is_active', 'is_blocked',
            'created_at', 'playlists', 'favorite_films_count',
            'reviews_count'
        ]
        read_only_fields = ['created_at']

    def get_favorite_films_count(self, obj):
        """Получить количество избранных фильмов"""
        return obj.favorite_films.count()

    def get_reviews_count(self, obj):
        """Получить количество отзывов пользователя"""
        return obj.film_reviews.count()


class AuthTokenSerializer(serializers.Serializer):
    """Сериализатор для авторизации пользователя и получения токена"""
    username = serializers.CharField(label='Имя пользователя')
    password = serializers.CharField(
        label='Пароль',
        style={'input_type': 'password'},
        trim_whitespace=False,
        write_only=True
    )
    token = serializers.CharField(label='Токен', read_only=True)

    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')

        if username and password:
            user = authenticate(request=self.context.get('request'), username=username, password=password)

            if not user:
                msg = 'Неверные учетные данные. Пожалуйста, проверьте имя пользователя и пароль.'
                raise serializers.ValidationError(msg, code='authentication')
        else:
            msg = 'Должны быть предоставлены имя пользователя и пароль.'
            raise serializers.ValidationError(msg, code='required')

        attrs['user'] = user
        return attrs
