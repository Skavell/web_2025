from django.urls import path
from . import views

app_name = 'films'

urlpatterns = [
    path('', views.MainPageView.as_view(), name='main'),
    path('films/', views.FilmListView.as_view(), name='film_list'),
    path('film/<slug:slug>/', views.FilmDetailView.as_view(), name='film_detail'),

    # Отзывы
    path('film/<slug:slug>/review/add/', views.ReviewCreateView.as_view(), name='review_create'),
    path('review/<int:review_id>/edit/', views.ReviewUpdateView.as_view(), name='review_edit'),
    path('review/<int:review_id>/delete/', views.ReviewDeleteView.as_view(), name='review_delete'),

    # Избранное (AJAX)
    path('film/<slug:slug>/favorite/add/', views.AddToFavoritesView.as_view(), name='add_favorite'),
    path('film/<slug:slug>/favorite/remove/', views.RemoveFromFavoritesView.as_view(), name='remove_favorite'),

    # Модерация отзывов
    path('moderation/reviews/', views.ReviewsModerationListView.as_view(), name='reviews_moderation'),
    path('moderation/review/<int:review_id>/approve/', views.ReviewApproveView.as_view(), name='review_approve'),
    path('moderation/review/<int:review_id>/mark-spam/', views.ReviewMarkAsSpamView.as_view(), name='review_mark_spam'),
]
