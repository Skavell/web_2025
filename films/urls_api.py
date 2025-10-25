from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views_api import FilmViewSet, ReviewViewSet, FavoriteViewSet, PlaylistViewSet, ObtainAuthToken, UserAuthInfoView

router = DefaultRouter()
router.register(r'films', FilmViewSet, basename='film')
router.register(r'reviews', ReviewViewSet, basename='review')
router.register(r'favorites', FavoriteViewSet, basename='favorite')
router.register(r'playlists', PlaylistViewSet, basename='playlist')

urlpatterns = [
    path('', include(router.urls)),
    path('auth/login/', ObtainAuthToken.as_view(), name='obtain-auth-token'),
    path('auth/me/', UserAuthInfoView.as_view(), name='user-auth-info'),
]
