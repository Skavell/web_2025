import django_filters
from django.db.models import Q, Avg
from .models import Film
from core.models import Genre, Country


class FilmFilterSet(django_filters.FilterSet):
    """FilterSet для фильтрации фильмов"""
    
    # Поля для фильтрации
    title = django_filters.CharFilter(
        field_name='russian_title',
        lookup_expr='icontains',
        label='Название'
    )
    
    genres = django_filters.ModelMultipleChoiceFilter(
        queryset=Genre.objects.all(),
        label='Жанр'
    )
    
    country = django_filters.ModelChoiceFilter(
        queryset=Country.objects.all(),
        label='Страна'
    )
    
    release_year = django_filters.CharFilter(
        field_name='release_date',
        method='filter_release_year',
        label='Год выпуска'
    )
    
    age_rating = django_filters.CharFilter(
        field_name='age_rating',
        lookup_expr='exact',
        label='Возрастной рейтинг'
    )
    
    runtime_min = django_filters.NumberFilter(
        field_name='runtime',
        lookup_expr='gte',
        label='Минимальная длительность (мин)'
    )
    
    runtime_max = django_filters.NumberFilter(
        field_name='runtime',
        lookup_expr='lte',
        label='Максимальная длительность (мин)'
    )
    
    status = django_filters.ChoiceFilter(
        choices=Film.Status.choices,
        label='Статус'
    )
    
    rating_min = django_filters.NumberFilter(
        method='filter_rating_min',
        label='Минимальный рейтинг'
    )
    
    rating_max = django_filters.NumberFilter(
        method='filter_rating_max',
        label='Максимальный рейтинг'
    )
    
    # Сортировка
    ordering = django_filters.OrderingFilter(
        fields=(
            ('release_date', 'release_date'),
            ('-release_date', 'release_date_desc'),
            ('russian_title', 'title'),
            ('-russian_title', 'title_desc'),
            ('created_at', 'created_at'),
            ('-created_at', 'created_at_desc'),
        ),
        label='Сортировка'
    )

    class Meta:
        model = Film
        fields = ['status']

    def filter_release_year(self, queryset, name, value):
        """Фильтрация по году выпуска"""
        if value:
            try:
                return queryset.filter(release_date__year=int(value))
            except (ValueError, TypeError):
                return queryset
        return queryset

    def filter_rating_min(self, queryset, name, value):
        """Фильтрация по минимальному рейтингу"""
        if value:
            return queryset.annotate(
                avg_rating=Avg('reviews__rating')
            ).filter(avg_rating__gte=value)
        return queryset

    def filter_rating_max(self, queryset, name, value):
        """Фильтрация по максимальному рейтингу"""
        if value:
            return queryset.annotate(
                avg_rating=Avg('reviews__rating')
            ).filter(avg_rating__lte=value)
        return queryset
