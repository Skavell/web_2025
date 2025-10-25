from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.shortcuts import redirect, get_object_or_404
from django.db.models import Count, Avg, Q
from django.utils import timezone
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.contrib import messages
from .models import Film, Genre, Review, Favorite
from .forms import ReviewForm
from django.db.models.functions import Round
from .mixins import AdminOrModeratorMixin, OwnerOrAdminMixin
from .auth_utils import is_admin_or_moderator
from .utils import get_user_favorite_film_ids


class MainPageView(TemplateView):
    template_name = 'films/main.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        # Топ по рейтингу (только проверенные отзывы, не спам)
        ctx['top_by_rating'] = (
            Film.published
            .annotate(
                avg_rating_raw=Avg(
                    'reviews__rating',
                    filter=Q(reviews__is_moderated=True, reviews__is_spam=False)
                )
            )
            .annotate(avg_rating=Round('avg_rating_raw', 1))
            .filter(avg_rating__isnull=False)
            .order_by('-avg_rating')[:6]
        )

        # Предстоящие релизы
        today = timezone.now().date()
        ctx['upcoming'] = Film.objects.filter(release_date__gt=today).order_by('release_date')[:6]

        # ТОП ПО ДОБАВЛЕНИЮ В ИЗБРАННОЕ
        ctx['top_favorites'] = (
            Film.published
            .annotate(favorites_count=Count('favorited_by'))
            .filter(favorites_count__gt=0)
            .order_by('-favorites_count')[:6]
        )

        # Передаём ID избранных фильмов пользователя в шаблон
        ctx['favorite_film_ids'] = get_user_favorite_film_ids(self.request.user)

        return ctx


class FilmListView(ListView):
    model = Film
    paginate_by = 12
    template_name = 'films/film_list.html'
    queryset = Film.objects.filter(status=Film.Status.RELEASED)

    def get_queryset(self):
        qs = Film.objects.filter(status=Film.Status.RELEASED)
        q = self.request.GET.get('q')
        genre = self.request.GET.get('genre')
        if q:
            qs = qs.filter(russian_title__icontains=q)
        if genre:
            qs = qs.filter(genres__id=genre)
        return qs.annotate(
            avg_rating=Round(
                Avg(
                    'reviews__rating',
                    filter=Q(reviews__is_moderated=True, reviews__is_spam=False)
                ),
                1
            )
        ).distinct().order_by('-release_date')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['genres'] = Genre.objects.all()
        context['selected_genre'] = self.request.GET.get('genre')
        context['favorite_film_ids'] = get_user_favorite_film_ids(self.request.user)

        return context


class FilmDetailView(DetailView):
    model = Film
    template_name = 'films/film_detail.html'
    slug_field = 'slug'
    slug_url_kwarg = 'slug'

    def get_queryset(self):
        return Film.objects.select_related('country').prefetch_related(
            'genres', 'reviews__user', 'film_people__person', 'film_people__role'
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        film = self.get_object()

        # Средний рейтинг (только из одобренных отзывов)
        context['avg_rating'] = (
            film.reviews.filter(is_moderated=True, is_spam=False).aggregate(avg=Round(Avg('rating'), 1))['avg']
        )

        # Модерированные отзывы (исключаем спам)
        context['reviews'] = film.reviews.filter(is_moderated=True, is_spam=False).order_by('-created_at')

        # Проверяем, в ли в избранном
        if self.request.user.is_authenticated:
            context['is_favorite'] = Favorite.objects.filter(
                user=self.request.user, film=film
            ).exists()
            # Проверяем, есть ли уже отзыв от пользователя
            user_review = film.reviews.filter(
                user=self.request.user
            ).first()
            context['user_review'] = user_review
            # Если отзыв отмечен как спам - показываем пользователю с уведомлением
            if user_review and user_review.is_spam:
                context['user_review_is_spam'] = True

        return context


class ReviewCreateView(LoginRequiredMixin, CreateView):
    """Создание отзыва"""
    model = Review
    form_class = ReviewForm
    template_name = 'films/review_form.html'

    def get_film(self):
        return get_object_or_404(Film, slug=self.kwargs['slug'])

    def form_valid(self, form):
        film = self.get_film()

        # Проверяем, что отзыв еще не существует
        existing = Review.objects.filter(
            user=self.request.user, film=film
        ).first()

        if existing:
            messages.warning(self.request, 'Вы уже оставили отзыв на этот фильм')
            return redirect(self.get_success_url())

        review = form.save(commit=False)
        review.user = self.request.user
        review.film = film
        review.save()
        messages.success(self.request, 'Ваш отзыв отправлен на модерацию')
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse_lazy('films:film_detail', kwargs={'slug': self.kwargs['slug']})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['film'] = self.get_film()
        return context


class ReviewUpdateView(LoginRequiredMixin, UpdateView):
    """Редактирование отзыва (только автор или модератор/админ - только текст)"""
    model = Review
    form_class = ReviewForm
    template_name = 'films/review_form.html'
    pk_url_kwarg = 'review_id'

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        # Разрешаем редактирование если:
        # 1. Пользователь - автор отзыва
        # 2. Пользователь - админ или модератор
        if obj.user != self.request.user and not is_admin_or_moderator(self.request.user):
            raise PermissionDenied("Вы не можете редактировать этот отзыв")
        return obj

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        # Если модератор редактирует чужой отзыв, отключаем поле оценки
        is_moderator_editing = (
            is_admin_or_moderator(self.request.user)
        ) and self.object.user != self.request.user
        kwargs['disable_rating'] = is_moderator_editing
        return kwargs

    def form_valid(self, form):
        # Если модератор редактирует чужой отзыв, не позволяем менять оценку
        is_moderator_editing = (
            is_admin_or_moderator(self.request.user)
        ) and self.object.user != self.request.user

        if is_moderator_editing:
            # Восстанавливаем оригинальную оценку
            self.object.rating = Review.objects.get(pk=self.object.pk).rating

        # Если отзыв был отмечен как спам, снимаем эту отметку
        if self.object.is_spam:
            self.object.is_spam = False

        # Всегда сбрасываем is_moderated при редактировании, чтобы отзыв отправился на повторную модерацию
        self.object.is_moderated = False
        messages.success(self.request, 'Отзыв обновлён')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('films:film_detail', kwargs={
            'slug': self.object.film.slug
        })

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['film'] = self.object.film
        context['is_edit'] = True
        # Передаём флаг для шаблона, если модератор редактирует чужой отзыв
        is_moderator_editing = (
            is_admin_or_moderator(self.request.user)
        ) and self.object.user != self.request.user
        context['is_moderator_editing'] = is_moderator_editing
        context['is_moderator_or_admin'] = is_admin_or_moderator(self.request.user)
        return context


class ReviewDeleteView(LoginRequiredMixin, DeleteView):
    """Удаление отзыва (автор, админ или модератор)"""
    model = Review
    pk_url_kwarg = 'review_id'

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        # Разрешаем удаление если:
        # 1. Пользователь - автор отзыва
        # 2. Пользователь - админ или модератор
        if obj.user != self.request.user and not is_admin_or_moderator(self.request.user):
            raise PermissionDenied("Вы не можете удалить этот отзыв")
        return obj

    def get_success_url(self):
        return reverse_lazy('films:film_detail', kwargs={
            'slug': self.object.film.slug
        })

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Отзыв удалён')
        response = super().delete(request, *args, **kwargs)
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'status': 'success'})
        return response


class AddToFavoritesView(LoginRequiredMixin, TemplateView):
    """AJAX добавление в избранное"""

    def post(self, request, *args, **kwargs):
        film = get_object_or_404(Film, slug=kwargs['slug'])
        favorite, created = Favorite.objects.get_or_create(
            user=request.user, film=film
        )
        return JsonResponse({
            'status': 'success',
            'message': 'Добавлено в избранное' if created else 'Уже в избранном',
            'is_favorite': True
        })


class RemoveFromFavoritesView(LoginRequiredMixin, TemplateView):
    """AJAX удаление из избранного"""

    def post(self, request, *args, **kwargs):
        film = get_object_or_404(Film, slug=kwargs['slug'])
        Favorite.objects.filter(user=request.user, film=film).delete()
        return JsonResponse({
            'status': 'success',
            'message': 'Удалено из избранного',
            'is_favorite': False
        })


class ReviewsModerationListView(AdminOrModeratorMixin, ListView):
    """Страница модерации отзывов для администраторов и модераторов"""
    model = Review
    template_name = 'films/reviews_moderation.html'
    context_object_name = 'reviews'
    paginate_by = 20

    def get_queryset(self):
        # Показываем только отзывы, которые не одобрены и не отмечены как спам
        return Review.objects.filter(
            is_moderated=False,
            is_spam=False
        ).select_related('user', 'film').order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Подсчитываем количество отзывов, ожидающих модерации
        context['pending_count'] = Review.objects.filter(
            is_moderated=False,
            is_spam=False
        ).count()
        return context


class ReviewApproveView(AdminOrModeratorMixin, TemplateView):
    """Одобрение отзыва"""
    def post(self, request, *args, **kwargs):
        review = get_object_or_404(Review, pk=kwargs['review_id'])
        review.is_moderated = True
        review.save()
        messages.success(request, 'Отзыв одобрен')
        return redirect('films:reviews_moderation')


class ReviewMarkAsSpamView(AdminOrModeratorMixin, TemplateView):
    """Отметить отзыв как спам"""
    def post(self, request, *args, **kwargs):
        review = get_object_or_404(Review, pk=kwargs['review_id'])
        review.is_spam = True
        review.save()
        messages.success(request, 'Отзыв отмечен как спам')
        return redirect('films:reviews_moderation')
