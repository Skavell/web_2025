from django import forms
from .models import Film, Review
from django.utils import timezone
from .utils import MIN_REVIEW_LENGTH, validate_review_content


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


class ReviewForm(forms.ModelForm):
    """Форма для создания и редактирования отзывов"""

    RATING_CHOICES = [(i, f'{i} ⭐') for i in range(1, 11)]

    rating = forms.ChoiceField(
        choices=RATING_CHOICES,
        widget=forms.RadioSelect,
        label='Ваша оценка',
        required=True
    )

    class Meta:
        model = Review
        fields = ['rating', 'text']
        widgets = {
            'text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 8,
                'placeholder': 'Поделитесь своими впечатлениями о фильме...',
                'style': 'background: rgba(255,255,255,0.05); border-color: rgba(229, 9, 20, 0.3); color: #fff;'
            })
        }
        labels = {
            'text': 'Ваше мнение'
        }

    def __init__(self, *args, disable_rating=False, **kwargs):
        super().__init__(*args, **kwargs)
        if disable_rating:
            self.fields['rating'].disabled = True
            self.fields['rating'].help_text = 'Модератор не может изменять оценку'

    def clean_text(self):
        text = self.cleaned_data.get('text')
        if text and len(text) < MIN_REVIEW_LENGTH:
            raise forms.ValidationError(f'Отзыв должен содержать минимум {MIN_REVIEW_LENGTH} символов')

        # Проверка на запрещённые слова
        if text:
            validate_review_content(text)

        return text

    def clean_rating(self):
        rating = self.cleaned_data.get('rating')
        if rating:
            try:
                rating_int = int(rating)
                if rating_int < 1 or rating_int > 10:
                    raise forms.ValidationError('Рейтинг должен быть от 1 до 10')
            except (ValueError, TypeError):
                raise forms.ValidationError('Некорректное значение рейтинга')
        return rating
