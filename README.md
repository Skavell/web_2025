# 🎬 Кинотека - API сайта с информацией о фильмах

Полнофункциональное веб-приложение Django REST Framework для управления информацией о фильмах, рецензиях и плейлистами с поддержкой различных ролей пользователей.

## 📋 Оглавление

- [Функциональность](#функциональность)
- [Архитектура](#архитектура)
- [Установка](#установка)
- [Запуск](#запуск)
- [API Документация](#api-документация)
- [Тестирование](#тестирование)
- [Реализованные требования](#реализованные-требования)

## ✨ Функциональность

### 1️⃣ Роли пользователей

#### Администратор
- ✅ Добавление, редактирование, удаление фильмов
- ✅ Управление категориями (жанры, страны)
- ✅ Модерация отзывов (одобрение, редактирование, удаление)
- ✅ Просмотр аналитики и популярности контента
- ✅ Управление пользователями и их ролями

#### Пользователь
- ✅ Просмотр каталога фильмов с фильтрацией и сортировкой
- ✅ Создание и редактирование плейлистов
- ✅ Добавление фильмов в избранное
- ✅ Оставление отзывов и выставление оценок
- ✅ Просмотр истории просмотров

### 2️⃣ Валидация данных

✅ **Уникальность фильма**: Невозможно создать два фильма с одинаковым названием и годом выпуска
✅ **Права доступа**: Только администратор или автор может редактировать/удалять содержимое
✅ **Фильтрация контента**: Отзывы проверяются на запрещённые слова
✅ **Форматирование данных**: Все обязательные поля проверяются при создании

### 3️⃣ Оптимизация запросов

- `select_related()` для связанных объектов (Country, User)
- `prefetch_related()` для многие-ко-многим (Genres, Reviews, Views)
- Аннотации для вычисления среднего рейтинга и количества просмотров

### 4️⃣ Сериализаторы

- `SerializerMethodField` для вычисляемых полей
- Передача контекста для персонализации данных
- Валидация на уровне сериализатора

### 5️⃣ Фильтрация

FilterSet с поддержкой:
- Поиска по названию
- Фильтрации по жанру, стране, году выпуска
- Фильтрации по рейтингу и длительности
- Множественной сортировки

### 6️⃣ Тестирование

✅ 25+ тестов покрывают:
- Валидацию моделей
- Форматирование данных
- Права доступа
- Фильтрацию и поиск
- Операции CRUD

## 🏗️ Архитектура

### Моделиданных

```
User (Пользователь)
├── Role (ADMIN, USER, MODERATOR)
├── is_blocked (статус блокировки)
└── created_at, updated_at

Film (Фильм)
├── Status (DRAFT, RELEASED, ARCHIVED)
├── genres (ManyToMany -> Genre)
├── country (ForeignKey -> Country)
├── reviews (Reverse FK)
├── views (Reverse FK)
└── favorited_by (Reverse FK -> Favorite)

Review (Отзыв)
├── user (ForeignKey -> User)
├── film (ForeignKey -> Film)
├── rating (1-10)
├── is_moderated (проверен)
└── text (содержание)

Favorite (Избранное)
├── user (ForeignKey -> User)
└── film (ForeignKey -> Film)

Playlist (Плейлист)
├── user (ForeignKey -> User)
├── films (ManyToMany -> Film)
└── title, description

FilmView (Просмотр)
├── user (ForeignKey -> User)
├── film (ForeignKey -> Film)
└── duration_watched
```

## 🚀 Установка

### Требования
- Python 3.8+
- Django 4.2+
- Django REST Framework 3.14+
- PostgreSQL/SQLite

### Шаги установки

```bash
# Клонирование репозитория
git clone <repository-url>
cd kinoteka_project

# Создание виртуального окружения
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# или
.venv\Scripts\activate  # Windows

# Установка зависимостей
pip install -r requirements.txt

# Создание миграций
python manage.py makemigrations

# Применение миграций
python manage.py migrate

# Создание суперпользователя
python manage.py createsuperuser

# Загрузка тестовых данных
python manage.py shell < scripts/load_demo_data.py
```

## 🔧 Запуск

### Запуск разработчика сервера
```bash
python manage.py runserver
```

Доступные URL:
- Django Admin: http://localhost:8000/admin/
- API Docs (Swagger): http://localhost:8000/api/docs/
- API Schema: http://localhost:8000/api/schema/

### Запуск тестов
```bash
# Все тесты
python manage.py test tests.test_films

# Конкретный тест класс
python manage.py test tests.test_films.FilmModelTests

# С подробным выводом
python manage.py test tests.test_films -v 2

# С покрытием (требуется coverage)
coverage run --source='films,users' manage.py test
coverage report
```

## 📚 API Документация

### Base URL
```
http://localhost:8000/api/v1
```

### Аутентификация
```bash
# Получить токен
POST /api-token-auth/
{
    "username": "user",
    "password": "password"
}

# Использовать токен
Authorization: Token <token>
```

### Endpoints

#### Фильмы
```
GET    /films/                              # Список фильмов (с фильтрацией)
GET    /films/{slug}/                       # Детали фильма
POST   /films/                              # Создать фильм (ADMIN)
PUT    /films/{slug}/                       # Обновить фильм (ADMIN)
DELETE /films/{slug}/                       # Удалить фильм (ADMIN)
POST   /films/{slug}/add_to_favorites/      # Добавить в избранное
DELETE /films/{slug}/remove_from_favorites/ # Удалить из избранного
GET    /films/{slug}/reviews/               # Отзывы о фильме
POST   /films/{slug}/add_review/            # Добавить отзыв
POST   /films/{slug}/record_view/           # Записать просмотр
```

#### Отзывы
```
GET    /reviews/                            # Список отзывов
POST   /reviews/                            # Создать отзыв
GET    /reviews/{id}/                       # Детали отзыва
PUT    /reviews/{id}/                       # Обновить отзыв
DELETE /reviews/{id}/                       # Удалить отзыв
POST   /reviews/{id}/moderate/              # Модерировать (ADMIN)
```

#### Плейлисты
```
GET    /playlists/                          # Мои плейлисты
POST   /playlists/                          # Создать плейлист
GET    /playlists/{id}/                     # Детали плейлиста
PUT    /playlists/{id}/                     # Обновить плейлист
DELETE /playlists/{id}/                     # Удалить плейлист
```

#### Избранное
```
GET    /favorites/                          # Мои избранные
POST   /favorites/                          # Добавить в избранное
```

### Параметры фильтрации

```
GET /films/?genres=1&release_year=2024&rating_min=7&runtime_min=100&status=RELEASED&ordering=-release_date

Параметры:
- genres          : ID жанра (можно множественное)
- title           : поиск по названию
- release_year    : год выпуска
- rating_min      : минимальный рейтинг
- rating_max      : максимальный рейтинг
- runtime_min     : минимальная длительность
- runtime_max     : максимальная длительность
- country         : ID страны
- age_rating      : возрастной рейтинг
- status          : статус (DRAFT, RELEASED, ARCHIVED)
- ordering        : сортировка (-release_date, title, created_at)
```

## 🧪 Тестирование

### Покрытие тестами

- **Модели** (7 тестов): Создание, форматирование, валидация, расчёты
- **API** (18 тестов): CRUD операции, права доступа, фильтрация, поиск

### Примеры тестов

```python
# Тест модели
def test_get_formatted_duration(self):
    """Тест форматирования длительности фильма"""
    film.runtime = 125  # 2ч 5м
    assert film.get_formatted_duration() == '2ч 5м'

# Тест API
def test_add_film_to_favorites(self):
    """Тест добавления фильма в избранное"""
    response = self.client.post(f'/api/v1/films/{film.slug}/add_to_favorites/')
    assert response.status_code == 201
    assert Favorite.objects.filter(user=user, film=film).exists()
```

### Запуск конкретного теста

```bash
python manage.py test tests.test_films.FilmModelTests.test_duplicate_film_validation
```

## 📊 Реализованные требования

### ✅ Основные задания

#### 1. Бизнес-логика и роли пользователей
- [x] Администратор с полными правами управления
- [x] Пользователь с базовыми правами
- [x] Модератор с правами на модерацию контента

#### 2. Валидация данных (4/4 требований)
- [x] Уникальность фильма по названию и году выпуска
- [x] Проверка прав доступа при редактировании/удалении
- [x] Фильтрация запрещённых слов в отзывах
- [x] Валидация формата данных (обязательные поля)

#### 3. Оптимизация запросов (3/3)
- [x] select_related для связанных объектов
- [x] prefetch_related для ManyToMany
- [x] Аннотации для вычисления рейтинга и просмотров

#### 4. Сериализаторы (2/2)
- [x] SerializerMethodField для вычисляемых полей
- [x] Передача контекста в сериализатор

#### 5. Аннотации (2/2)
- [x] Средний рейтинг фильма
- [x] Количество просмотров

#### 6. Фильтрация (FilterSet)
- [x] Фильтрация по жанру, стране, году
- [x] Фильтрация по рейтингу и длительности
- [x] Поиск и множественная сортировка

#### 7. Тестирование (25+ тестов)
- [x] Тесты валидации моделей
- [x] Тесты API endpoints
- [x] Тесты прав доступа
- [x] Тесты фильтрации и поиска

#### 8. Postman коллекция
- [x] Киненека_API.postman_collection.json с примерами всех endpoints

### 📁 Файловая структура

```
kinoteka_project/
├── films/
│   ├── models.py           # Модели (Film, Review, Favorite, Playlist, FilmView)
│   ├── serializers.py      # Сериализаторы с SerializerMethodField
│   ├── views_api.py        # API ViewSets с оптимизацией и валидацией
│   ├── filters.py          # FilterSet для фильтрации
│   ├── permissions.py      # Пользовательские permissions
│   ├── urls_api.py         # API URLs
│   └── admin.py            # Admin настройки
├── users/
│   ├── models.py           # User модель с ролями
│   └── admin.py            # User admin
├── core/
│   ├── models.py           # Genre, Country, Role
│   └── admin.py            # Core admin
├── tests/
│   ├── test_films.py       # 25+ тестов
│   ├── factories.py        # Factory Boy factories
│   └── conftest.py         # Pytest конфигурация
├── kinoteka/
│   ├── settings.py         # DRF, django-filter конфигурация
│   └── urls.py             # Главные URLs с API endpoints
├── TECHNICAL_REQUIREMENTS.md  # Техническая документация
├── Kinoteka_API.postman_collection.json  # Postman коллекция
├── requirements.txt        # Зависимости
└── manage.py
```

## 🔐 Примеры запросов

### Получить список фильмов с фильтрацией
```bash
curl -X GET "http://localhost:8000/api/v1/films/?genres=1&release_year=2024&rating_min=7" \
  -H "Authorization: Token YOUR_TOKEN"
```

### Создать плейлист
```bash
curl -X POST "http://localhost:8000/api/v1/playlists/" \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Мои любимые фильмы",
    "description": "Коллекция лучших фильмов",
    "films_ids": [1, 2, 3]
  }'
```

### Добавить отзыв
```bash
curl -X POST "http://localhost:8000/api/v1/films/interstellar-2014/add_review/" \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "rating": 9,
    "text": "Отличный фильм!"
  }'
```

## 📝 Лицензия

MIT License

## 👨‍💻 Автор

Разработано как курсовая работа по Django и DRF

---

**Статус**: ✅ Готово к использованию
**Версия**: 1.0.0
**Последнее обновление**: 2024

