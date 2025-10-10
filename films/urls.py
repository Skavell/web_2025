from django.urls import path
from . import views
app_name = 'films'
urlpatterns = [path('', views.MainPageView.as_view(), name='main'), path('films/', views.FilmListView.as_view(), name='film_list'), path('films/search/', views.SearchView.as_view(), name='film_search'), path('film/<int:pk>/', views.FilmDetailView.as_view(), name='film_detail'), path('film/add/', views.FilmCreateView.as_view(), name='film_add'), path('film/<int:pk>/edit/', views.FilmUpdateView.as_view(), name='film_edit'), path('film/<int:pk>/delete/', views.FilmDeleteView.as_view(), name='film_delete'),]
