import uuid
import string
import random

from django.utils.text import slugify
from transliterate import translit


def generate_unique_slug(title, exclude_id=None):
    """
    Генерирует уникальный слаг из названия и рандомных символов.
    Русский текст транслитерируется в английский.

    Args:
        title: Название для преобразования в слаг
        exclude_id: ID фильма для исключения при проверке на дубликаты (при редактировании)

    Returns:
        str: Уникальный слаг на английском языке
    """
    # Импортируем Film внутри функции чтобы избежать циклического импорта
    from films.models import Film

    # Транслитерируем русский текст в английский (reversed=True преобразует кириллицу в латиницу)
    transliterated_title = translit(title, language_code='ru', reversed=True)

    # Применяем slugify к транслитерированному тексту
    base_slug = slugify(transliterated_title)

    # Если слаг получился пустым, используем UUID
    if not base_slug:
        base_slug = 'film'

    # Проверяем, свободен ли базовый слаг (используем позднее связывание)
    query = Film.objects.filter(slug=base_slug)
    if exclude_id:
        query = query.exclude(pk=exclude_id)

    if not query.exists():
        return base_slug

    # Если базовый слаг занят, добавляем рандомный суффикс
    # Используем комбинацию букв и цифр для более коротких слагов
    random_suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
    unique_slug = f"{base_slug}-{random_suffix}"

    # Проверяем, свободен ли новый слаг
    query = Film.objects.filter(slug=unique_slug)
    if exclude_id:
        query = query.exclude(pk=exclude_id)

    if not query.exists():
        return unique_slug

    # На случай, если даже со случайным суффиксом произошёл конфликт (очень маловероятно)
    return f"{base_slug}-{uuid.uuid4().hex[:8]}"


# Утилиты для приложения films

# Константы для валидации контента
FORBIDDEN_WORDS = [
    'spam', 'hate', 'scam', 'fake'
]

MIN_REVIEW_LENGTH = 10
MAX_REVIEW_LENGTH = 5000


def validate_review_content(text: str) -> None:
    """
    Валидация содержания отзыва на запрещённые слова.
    
    Args:
        text: Текст отзыва для проверки
        
    Raises:
        ValueError: Если в тексте найдены запрещённые слова
    """
    if not text:
        return
    
    text_lower = text.lower()
    for word in FORBIDDEN_WORDS:
        if word in text_lower:
            raise ValueError(
                'Отзыв содержит запрещённые слова или выражения.'
            )


def get_user_favorite_film_ids(user) -> set:
    """
    Получить ID избранных фильмов пользователя.
    
    Args:
        user: Объект пользователя
        
    Returns:
        set: Множество ID избранных фильмов
    """
    if user.is_authenticated:
        return set(
            user.favorite_films.values_list('film_id', flat=True)
        )
    return set()
