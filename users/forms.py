from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


# Общие атрибуты для текстовых полей
FORM_CONTROL_ATTRS = {'class': 'form-control'}
PASSWORD_ATTRS = {**FORM_CONTROL_ATTRS}


class CustomUserCreationForm(UserCreationForm):
    """Кастомная форма регистрации для модели User"""
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            **FORM_CONTROL_ATTRS,
            'placeholder': 'Email'
        })
    )
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            **FORM_CONTROL_ATTRS,
            'placeholder': 'Имя пользователя'
        })
    )
    password1 = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={
            **PASSWORD_ATTRS,
            'placeholder': 'Пароль'
        })
    )
    password2 = forms.CharField(
        label='Подтверждение пароля',
        widget=forms.PasswordInput(attrs={
            **PASSWORD_ATTRS,
            'placeholder': 'Подтвердите пароль'
        })
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Пользователь с таким email уже зарегистрирован')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class UserProfileEditForm(forms.ModelForm):
    """Форма для редактирования профиля пользователя"""
    first_name = forms.CharField(
        label='Имя',
        required=False,
        widget=forms.TextInput(attrs={
            **FORM_CONTROL_ATTRS,
            'placeholder': 'Ваше имя'
        })
    )
    last_name = forms.CharField(
        label='Фамилия',
        required=False,
        widget=forms.TextInput(attrs={
            **FORM_CONTROL_ATTRS,
            'placeholder': 'Ваша фамилия'
        })
    )
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={
            **FORM_CONTROL_ATTRS,
            'placeholder': 'Ваш email'
        })
    )
    bio = forms.CharField(
        label='О себе',
        required=False,
        widget=forms.Textarea(attrs={
            **FORM_CONTROL_ATTRS,
            'placeholder': 'Расскажите о себе...',
            'rows': 4
        })
    )
    avatar = forms.ImageField(
        label='Аватар',
        required=False,
        widget=forms.FileInput(attrs={
            **FORM_CONTROL_ATTRS,
            'accept': 'image/*'
        })
    )

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'bio', 'avatar')

    def clean_email(self):
        email = self.cleaned_data.get('email')
        # Проверяем, что email не используется другим пользователем
        if User.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Пользователь с таким email уже зарегистрирован')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
        return user
