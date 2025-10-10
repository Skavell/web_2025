from django import forms
from .models import Film
from django.utils import timezone


class FilmForm(forms.ModelForm):
    class Meta:
        model = Film
        fields = ['russian_title', 'original_title', 'slug', 'synopsis', 'release_date', 'runtime', 'language', 'country', 'age_rating', 'status', 'poster', 'trailer_url', 'genres']
    def clean_release_date(self):
        rd = self.cleaned_data.get('release_date')
        status = self.cleaned_data.get('status')
        if status == Film.Status.RELEASED and rd and rd > timezone.now().date():
            raise forms.ValidationError('Дата релиза не может быть в будущем для релизного статуса')
        return rd
