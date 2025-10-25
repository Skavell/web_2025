from django.views.generic import TemplateView, CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.contrib import messages
from .models import User
from .forms import CustomUserCreationForm, UserProfileEditForm


class RegisterView(CreateView):
    """Регистрация нового пользователя"""
    form_class = CustomUserCreationForm
    template_name = 'users/register.html'
    success_url = reverse_lazy('users:login')

    def form_valid(self, form):
        response = super().form_valid(form)
        user = form.save(commit=False)
        user.role = User.Role.USER
        user.save()
        return response


class ProfileEditView(LoginRequiredMixin, UpdateView):
    """Редактирование профиля пользователя"""
    model = User
    form_class = UserProfileEditForm
    template_name = 'users/profile_edit.html'
    success_url = reverse_lazy('users:profile')

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, 'Ваш профиль успешно обновлён!')
        return super().form_valid(form)


class ProfileView(LoginRequiredMixin, TemplateView):
    """Профиль пользователя"""
    template_name = 'users/profile.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # Статистика
        context['favorite_films_count'] = user.favorite_films.count()
        context['reviews_count'] = user.film_reviews.count()
        context['playlists'] = user.playlists.all()
        context['user_reviews'] = user.film_reviews.select_related('film').order_by('-created_at')

        return context
