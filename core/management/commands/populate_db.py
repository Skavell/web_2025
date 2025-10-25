from django.core.management.base import BaseCommand
from django.utils import timezone
from django.utils.text import slugify
from datetime import datetime, timedelta
import random

from users.models import User
from core.models import Genre, Country, Role
from people.models import Person
from films.models import Film, FilmPerson, Review
from news.models import NewsArticle


class Command(BaseCommand):
    help = 'Заполняет БД осмысленными данными для тестирования'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Начало заполнения БД...'))

        # Создаём жанры
        self.create_genres()
        # Создаём страны
        self.create_countries()
        # Создаём роли
        self.create_roles()
        # Создаём персон
        self.create_persons()
        # Создаём пользователей
        self.create_users()
        # Создаём фильмы
        self.create_films()
        # Создаём рецензии
        self.create_reviews()
        # Создаём новости
        self.create_news()

        self.stdout.write(self.style.SUCCESS('✅ БД успешно заполнена!'))

    def create_genres(self):
        genres_data = [
            ('Драма', 'drama'),
            ('Боевик', 'action'),
            ('Научная фантастика', 'sci-fi'),
            ('Триллер', 'thriller'),
            ('Комедия', 'comedy'),
            ('Ужасы', 'horror'),
            ('Приключения', 'adventure'),
            ('Романтика', 'romance'),
            ('Детектив', 'detective'),
            ('Фэнтези', 'fantasy'),
            ('Анимация', 'animation'),
            ('Документальный', 'documentary'),
        ]

        for name, slug in genres_data:
            Genre.objects.get_or_create(name=name, defaults={'slug': slug})

        self.stdout.write(self.style.SUCCESS('✓ Жанры созданы'))

    def create_countries(self):
        countries_data = [
            ('США', 'US'),
            ('Россия', 'RU'),
            ('Великобритания', 'GB'),
            ('Франция', 'FR'),
            ('Германия', 'DE'),
            ('Япония', 'JP'),
            ('Индия', 'IN'),
            ('Китай', 'CN'),
            ('Канада', 'CA'),
            ('Австралия', 'AU'),
        ]

        for name, iso_code in countries_data:
            Country.objects.get_or_create(name=name, defaults={'iso_code': iso_code})

        self.stdout.write(self.style.SUCCESS('✓ Страны созданы'))

    def create_roles(self):
        roles_data = [
            'Режиссёр',
            'Сценарист',
            'Актёр',
            'Актриса',
            'Продюсер',
            'Оператор',
            'Композитор',
            'Монтажер',
        ]

        for role_name in roles_data:
            Role.objects.get_or_create(name=role_name)

        self.stdout.write(self.style.SUCCESS('✓ Роли созданы'))

    def create_persons(self):
        persons_data = [
            ('Кристофер Нолан', '1970-07-30', 'Британо-американский режиссёр, известный своими сложными, нелинейными сюжетами и амбициозными проектами.'),
            ('Леонардо ДиКаприо', '1974-11-11', 'Американский актёр, получивший множество номинаций на "Оскар". Известен ролями в фильмах Кристофера Нолана.'),
            ('Том Харди', '1977-09-15', 'Британский актёр, известный ролями в боевиках и драмах. Звезда фильмов Нолана.'),
            ('Роберт Дауни-младший', '1965-04-04', 'Американский актёр, мировая звезда кинематографа, известен роль Железного человека.'),
            ('Скарлетт Йоханссон', '1984-11-22', 'Американская актриса, одна из самых высокооплачиваемых звёзд Голливуда.'),
            ('Хидлестон Том', '1981-02-09', 'Британский актёр, знаменит ролью Локи в кинематографе Marvel.'),
            ('Зендая Коулман', '1996-09-01', 'Американская актриса и певица, звезда молодёжных проектов.'),
            ('Вин Дизель', '1978-07-18', 'Американский актёр, известен экшн-фильмами и серией "Форсаж".'),
            ('Эмма Стоун', '1988-11-06', 'Американская актриса, лауреат "Оскара", известна ролями в качественном кино.'),
            ('Джоэль Эдгертон', '1983-06-23', 'Австралийский актёр, режиссёр и сценарист, работавший в голливудских проектах.'),
            ('Дени Вильнёв', '1967-10-03', 'Канадский режиссёр, создатель "Бегущего по лезвию 2049" и "Дюны".'),
            ('Квентин Тарантино', '1963-03-27', 'Американский режиссёр, известен стилистичными диалогами и нелинейными сюжетами.'),
        ]

        for name, birth_date, biography in persons_data:
            slug = slugify(name)
            Person.objects.get_or_create(
                slug=slug,
                defaults={
                    'full_name': name,
                    'birth_date': birth_date,
                    'biography': biography,
                }
            )

        self.stdout.write(self.style.SUCCESS('✓ Персоны созданы'))

    def create_users(self):
        # Admin пользователь
        User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@kinoteka.ru',
                'password': 'admin123',
                'is_staff': True,
                'is_superuser': True,
                'role': User.Role.ADMIN,
                'first_name': 'Администратор',
                'last_name': 'Кинотеки',
            }
        )

        # Модератор
        User.objects.get_or_create(
            username='moderator',
            defaults={
                'email': 'moderator@kinoteka.ru',
                'password': 'mod123',
                'role': User.Role.MODERATOR,
                'first_name': 'Модератор',
                'last_name': 'Кинотеки',
            }
        )

        # Обычные пользователи
        users_data = [
            ('ivan_petrov', 'ivan@example.com', 'Иван', 'Петров'),
            ('maria_sidorova', 'maria@example.com', 'Мария', 'Сидорова'),
            ('alexei_sokolov', 'alexei@example.com', 'Алексей', 'Соколов'),
            ('elena_volkova', 'elena@example.com', 'Елена', 'Волкова'),
            ('dmitry_lebedev', 'dmitry@example.com', 'Дмитрий', 'Лебедев'),
            ('oksana_smirnova', 'oksana@example.com', 'Оксана', 'Смирнова'),
            ('sergei_popov', 'sergei@example.com', 'Сергей', 'Попов'),
            ('natalia_egorova', 'natalia@example.com', 'Наталья', 'Егорова'),
            ('viktor_morozov', 'viktor@example.com', 'Виктор', 'Морозов'),
            ('yulia_sorokina', 'yulia@example.com', 'Юлия', 'Сорокина'),
        ]

        for username, email, first_name, last_name in users_data:
            User.objects.get_or_create(
                username=username,
                defaults={
                    'email': email,
                    'first_name': first_name,
                    'last_name': last_name,
                    'role': User.Role.USER,
                }
            )

        self.stdout.write(self.style.SUCCESS('✓ Пользователи созданы'))

    def create_films(self):
        films_data = [
            {
                'russian_title': 'Интерстеллар',
                'original_title': 'Interstellar',
                'slug': 'interstellar',
                'synopsis': 'Группа астронавтов совершает путешествие сквозь червоточину в поисках нового дома для человечества.',
                'release_date': '2014-11-07',
                'runtime': 169,
                'language': 'Английский',
                'age_rating': '12+',
                'status': Film.Status.RELEASED,
                'genres': ['Научная фантастика', 'Драма', 'Приключения'],
                'country': 'США',
            },
            {
                'russian_title': 'Начало',
                'original_title': 'Inception',
                'slug': 'inception',
                'synopsis': 'Вор, специализирующийся на корпоративном шпионаже с использованием передовой технологии разделения снов.',
                'release_date': '2010-07-16',
                'runtime': 148,
                'language': 'Английский',
                'age_rating': '12+',
                'status': Film.Status.RELEASED,
                'genres': ['Научная фантастика', 'Триллер', 'Боевик'],
                'country': 'США',
            },
            {
                'russian_title': 'Матрица',
                'original_title': 'The Matrix',
                'slug': 'the-matrix',
                'synopsis': 'Компьютерный хакер узнаёт от таинственных мятежников правду о его мире.',
                'release_date': '1999-03-31',
                'runtime': 136,
                'language': 'Английский',
                'age_rating': '16+',
                'status': Film.Status.RELEASED,
                'genres': ['Научная фантастика', 'Боевик', 'Триллер'],
                'country': 'США',
            },
            {
                'russian_title': 'Тёмный рыцарь',
                'original_title': 'The Dark Knight',
                'slug': 'the-dark-knight',
                'synopsis': 'Когда угроза известная как Джокер возникает на горизонте, Бэтмен должен принять одно из величайших психологических испытаний.',
                'release_date': '2008-07-18',
                'runtime': 152,
                'language': 'Английский',
                'age_rating': '12+',
                'status': Film.Status.RELEASED,
                'genres': ['Боевик', 'Криминал', 'Драма'],
                'country': 'США',
            },
            {
                'russian_title': 'Форсаж 7',
                'original_title': 'Furious 7',
                'slug': 'furious-7',
                'synopsis': 'Доминик Торетто и его команда собираются для финального побега против грозного врага.',
                'release_date': '2015-04-03',
                'runtime': 137,
                'language': 'Английский',
                'age_rating': '12+',
                'status': Film.Status.RELEASED,
                'genres': ['Боевик', 'Приключения'],
                'country': 'США',
            },
            {
                'russian_title': 'Дюна',
                'original_title': 'Dune',
                'slug': 'dune',
                'synopsis': 'Молодой человек отправляется на опасную планету для защиты будущего своей семьи и людей.',
                'release_date': '2021-10-22',
                'runtime': 155,
                'language': 'Английский',
                'age_rating': '12+',
                'status': Film.Status.RELEASED,
                'genres': ['Научная фантастика', 'Приключения', 'Фэнтези'],
                'country': 'США',
            },
            {
                'russian_title': 'Бегущий по лезвию 2049',
                'original_title': 'Blade Runner 2049',
                'slug': 'blade-runner-2049',
                'synopsis': 'Полицейский, ищущий репликантов, раскрывает секрет, который может изменить общество.',
                'release_date': '2017-10-06',
                'runtime': 163,
                'language': 'Английский',
                'age_rating': '16+',
                'status': Film.Status.RELEASED,
                'genres': ['Научная фантастика', 'Триллер', 'Детектив'],
                'country': 'США',
            },
            {
                'russian_title': 'Бойцовский клуб',
                'original_title': 'Fight Club',
                'slug': 'fight-club',
                'synopsis': 'Недовольный своей жизнью офисный работник формирует подпольный клуб с целью пробудить скрытые инстинкты.',
                'release_date': '1999-10-15',
                'runtime': 139,
                'language': 'Английский',
                'age_rating': '18+',
                'status': Film.Status.RELEASED,
                'genres': ['Драма', 'Триллер'],
                'country': 'США',
            },
            {
                'russian_title': 'Паук-человек: Нет пути домой',
                'original_title': 'Spider-Man: No Way Home',
                'slug': 'spider-man-no-way-home',
                'synopsis': 'Питер Паркер обращается к Доктору Стрэнджу, но заклинание открывает мультивселенную.',
                'release_date': '2021-12-17',
                'runtime': 159,
                'language': 'Английский',
                'age_rating': '12+',
                'status': Film.Status.RELEASED,
                'genres': ['Боевик', 'Приключения', 'Фэнтези'],
                'country': 'США',
            },
            {
                'russian_title': 'Авengers: Финал',
                'original_title': 'Avengers: Endgame',
                'slug': 'avengers-endgame',
                'synopsis': 'Оставшиеся Мстители должны собраться, чтобы обратить вспять действия Таноса.',
                'release_date': '2019-04-26',
                'runtime': 181,
                'language': 'Английский',
                'age_rating': '12+',
                'status': Film.Status.RELEASED,
                'genres': ['Боевик', 'Приключения', 'Научная фантастика'],
                'country': 'США',
            },
            {
                'russian_title': 'Криминальное чтиво',
                'original_title': 'Pulp Fiction',
                'slug': 'pulp-fiction',
                'synopsis': 'Истории преступников, боксёра, гангстера и его жены, кассира кафе переплетаются в Лос-Анджелесе.',
                'release_date': '1994-10-14',
                'runtime': 154,
                'language': 'Английский',
                'age_rating': '18+',
                'status': Film.Status.RELEASED,
                'genres': ['Криминал', 'Драма'],
                'country': 'США',
            },
            {
                'russian_title': 'Шерлок Холмс',
                'original_title': 'Sherlock Holmes',
                'slug': 'sherlock-holmes',
                'synopsis': 'Известный детектив и его помощник Ватсон расследуют таинственное дело в викторианском Лондоне.',
                'release_date': '2009-12-25',
                'runtime': 128,
                'language': 'Английский',
                'age_rating': '12+',
                'status': Film.Status.RELEASED,
                'genres': ['Детектив', 'Драма', 'Боевик'],
                'country': 'США',
            },
        ]

        for film_data in films_data:
            genres = film_data.pop('genres')
            country_name = film_data.pop('country')
            
            try:
                country = Country.objects.get(name=country_name)
                film_data['country'] = country
                
                film, created = Film.objects.get_or_create(
                    slug=film_data['slug'],
                    defaults=film_data
                )
                
                if created:
                    # Добавляем жанры
                    for genre_name in genres:
                        genre = Genre.objects.get(name=genre_name)
                        film.genres.add(genre)
            except Exception as e:
                self.stdout.write(self.style.WARNING(f'⚠ Ошибка при создании фильма: {e}'))

        self.stdout.write(self.style.SUCCESS('✓ Фильмы созданы'))

    def create_reviews(self):
        films = Film.objects.all()[:10]
        users = User.objects.filter(role=User.Role.USER)[:10]

        review_texts = [
            'Отличный фильм! Очень понравились визуальные эффекты и сюжет.',
            'Не всё понравилось, но в целом интересная история.',
            'Шедевр кинематографии! Пересмотрел несколько раз.',
            'Неплохо, но ожидал большего от этого режиссёра.',
            'Очень хороший фильм, рекомендую всем!',
            'Классика! Должен быть в коллекции каждого киномана.',
            'Интересный фильм, но немного затянут по времени.',
            'Потрясающее кино! Все актёры играют безупречно.',
            'Хороший фильм для вечерних просмотров с семьёй.',
            'Неудача года. Не рекомендую тратить своё время.',
        ]

        for film in films:
            for user in random.sample(list(users), min(3, len(users))):
                if not Review.objects.filter(film=film, user=user).exists():
                    Review.objects.create(
                        film=film,
                        user=user,
                        rating=random.randint(5, 10),
                        text=random.choice(review_texts),
                        is_moderated=True,
                        created_at=timezone.now() - timedelta(days=random.randint(1, 90))
                    )

        self.stdout.write(self.style.SUCCESS('✓ Рецензии созданы'))

    def create_news(self):
        news_data = [
            {
                'title': 'Новый фильм Кристофера Нолана в разработке',
                'slug': 'nolan-new-film',
                'content': 'Знаменитый режиссёр объявил о начале работы над новым амбициозным проектом. По слухам, это будет эпическая драма масштабными батальными сценами.',
                'author': 'Редакция Кинотеки',
            },
            {
                'title': 'Леонардо ДиКаприо получил номинацию на Оскар',
                'slug': 'dicaprio-oscars',
                'content': 'Легендарный актёр ещё раз номинирован на премию Академии за роль в недавно вышедшей драме. Это уже его 8-я номинация.',
                'author': 'Кино Обозреватель',
            },
            {
                'title': 'Вышел трейлер фильма "Дюна 2"',
                'slug': 'dune-2-trailer',
                'content': 'Долгожданный трейлер продолжения культовой киносаги "Дюна" теперь доступен во всех кинотеатрах мира. Режиссёр Денис Вильнёв обещает ещё более масштабные сцены.',
                'author': 'Редакция Кинотеки',
            },
            {
                'title': 'Том Харди присоединился к проекту "Железный человек 2"',
                'slug': 'tom-hardy-iron-man',
                'content': 'Известный британский актёр, по слухам, получил роль главного антагониста в новом фильме франшизы Marvel.',
                'author': 'Голливудские Новости',
            },
            {
                'title': 'Эмма Стоун готовится к съёмкам нового романтического фильма',
                'slug': 'emma-stone-new-film',
                'content': 'Лауреатка "Оскара" объявила о том, что в ближайшее время будет сниматься в новой романтической драме режиссёра Гретты Гервиг.',
                'author': 'Развлекательные Вести',
            },
            {
                'title': 'Премьера фильма "Матрица 4" была успешной',
                'slug': 'matrix-4-premiere',
                'content': 'Долгожданное продолжение культовой франшизы "Матрица" вышло в прокат и сразу получило положительные отзывы критиков и зрителей.',
                'author': 'Редакция Кинотеки',
            },
            {
                'title': 'Квентин Тарантино объявил о завершении карьеры',
                'slug': 'tarantino-final-film',
                'content': 'Культовый режиссёр объявил, что его следующий фильм будет последним в его карьере. Это вызвало волну обсуждений в киносообществе.',
                'author': 'Кино Критик',
            },
            {
                'title': 'Скарлетт Йоханссон приступила к съёмкам нового блокбастера',
                'slug': 'scarlett-new-blockbuster',
                'content': 'Одна из самых высокооплачиваемых актрис Голливуда начала работу над масштабным боевиком, который выйдет в следующем году.',
                'author': 'Развлекательные Вести',
            },
            {
                'title': 'Фестиваль кино в Канне представил лучшие фильмы года',
                'slug': 'cannes-festival-highlights',
                'content': 'Престижный кинофестиваль завершился, объявив победителей. Среди них несколько фильмов, которые уже получают признание критиков.',
                'author': 'Международные Кино Новости',
            },
            {
                'title': 'Новая студия получит права на франшизу "Звёздные войны"',
                'slug': 'star-wars-new-studio',
                'content': 'Известное киностудия объявила о том, что получила права на разработку новых проектов в легендарной вселенной "Звёздные войны".',
                'author': 'Голливудские Новости',
            },
            {
                'title': 'Том Харди говорит о своих любимых режиссёрах',
                'slug': 'tom-hardy-directors',
                'content': 'В интервью актёр поделился своими мыслями о работе с лучшими режиссёрами Голливуда и рассказал о будущих проектах.',
                'author': 'Кино Интервью',
            },
            {
                'title': 'Вышла книга о создании фильма "Интерстеллар"',
                'slug': 'interstellar-book',
                'content': 'Вышло издание, раскрывающее закулисные истории создания культового научно-фантастического фильма Кристофера Нолана.',
                'author': 'Редакция Кинотеки',
            },
        ]

        for news in news_data:
            NewsArticle.objects.get_or_create(
                slug=news['slug'],
                defaults={
                    **news,
                    'is_published': True,
                    'published_at': timezone.now() - timedelta(days=random.randint(1, 60))
                }
            )

        self.stdout.write(self.style.SUCCESS('✓ Новости созданы'))
