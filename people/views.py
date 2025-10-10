from django.views.generic import ListView, DetailView
from .models import Person
class PersonListView(ListView):
    model = Person
    template_name = 'people/person_list.html'
class PersonDetailView(DetailView):
    model = Person
    template_name = 'people/person_detail.html'
