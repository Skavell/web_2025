from django.views.generic import ListView, DetailView
from .models import Person


class PersonListView(ListView):
    """Список людей в кино"""
    model = Person
    template_name = 'people/person_list.html'
    paginate_by = 20
    context_object_name = 'people'

    def get_queryset(self):
        """Получить всех людей с оптимизацией"""
        return Person.objects.prefetch_related('person_films').order_by('first_name', 'last_name')


class PersonDetailView(DetailView):
    """Детальный вид человека"""
    model = Person
    template_name = 'people/person_detail.html'
    context_object_name = 'person'

    def get_queryset(self):
        """Получить человека с оптимизацией"""
        return Person.objects.prefetch_related('person_films__film', 'person_films__role')
