from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
from django.urls import reverse_lazy
from django.shortcuts import redirect
from django.db import models
from django.db.models import Count
from django.utils import timezone
import datetime
from .models import Film, Genre
from .forms import FilmForm


class MainPageView(TemplateView):
    template_name = 'films/main.html'
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['top_by_reviews'] = Film.objects.annotate(num_reviews=Count('reviews')).filter(num_reviews__gt=0).order_by('-num_reviews')[:10]
        ninety_days_ago = timezone.now().date() - datetime.timedelta(days=90)
        ctx['new_releases'] = Film.published.filter(release_date__gte=ninety_days_ago).order_by('-release_date')[:10]
        today = timezone.now().date()
        ctx['upcoming'] = Film.objects.filter(release_date__gt=today).order_by('release_date')[:10]
        return ctx


class FilmListView(ListView):
    model = Film
    # paginate_by = 12
    template_name = 'films/film_list.html'
    queryset = Film.objects.filter(status=Film.Status.RELEASED)

    def get_queryset(self):
        qs = Film.objects.all()
        q = self.request.GET.get('q')
        genre = self.request.GET.get('genre')
        if q:
            qs = qs.filter(russian_title__icontains=q)
        if genre:
            qs = qs.filter(genres__id=genre)
        return qs.distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['genres'] = Genre.objects.all()
        return context


class FilmDetailView(DetailView):
    model = Film
    template_name = 'films/film_detail.html'


class FilmCreateView(CreateView):
    model = Film
    form_class = FilmForm
    template_name = 'films/film_form.html'
    def form_valid(self, form):
        obj = form.save()
        return redirect(obj.get_absolute_url())


class FilmUpdateView(UpdateView):
    model = Film
    form_class = FilmForm
    template_name = 'films/film_form.html'


class FilmDeleteView(DeleteView):
    model = Film
    success_url = reverse_lazy('films:film_list')


class SearchView(ListView):
    model = Film
    template_name = 'films/search_results.html'
    def get_queryset(self):
        q = self.request.GET.get('q', '')
        qs = Film.objects.filter(models.Q(russian_title__icontains=q) | models.Q(original_title__icontains=q) | models.Q(genres__name__icontains=q)).distinct()
        return qs
