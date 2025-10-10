from django.views.generic import ListView, DetailView
from .models import NewsArticle
class NewsListView(ListView):
    model = NewsArticle
    template_name = 'news/news_list.html'
class NewsDetailView(DetailView):
    model = NewsArticle
    template_name = 'news/news_detail.html'
