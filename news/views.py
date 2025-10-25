from django.views.generic import ListView, DetailView
from django.db.models import Prefetch
from .models import NewsArticle


class NewsListView(ListView):
    """Список новостей"""
    model = NewsArticle
    template_name = 'news/news_list.html'
    paginate_by = 10
    context_object_name = 'news_list'

    def get_queryset(self):
        """Получить опубликованные новости с оптимизацией"""
        return NewsArticle.objects.filter(
            is_published=True
        ).order_by('-published_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Новости кинотеки'
        return context


class NewsDetailView(DetailView):
    """Детальный вид новости"""
    model = NewsArticle
    template_name = 'news/news_detail.html'
    slug_field = 'slug'
    slug_url_kwarg = 'slug'
    context_object_name = 'news'

    def get_queryset(self):
        """Получить только опубликованные новости"""
        return NewsArticle.objects.filter(is_published=True)
