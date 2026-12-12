### **action**

`action` - это адрес, на который браузер отправит данные формы:

```HTML
<form action="/notes/">  <!-- Относительный путь на нашем сайте -->
<form action="{% url 'notes_list' %}">  <!-- Тоже самое через Django ORM -->
<form action="https://api.example.com/submit"> <!-- Сторонний домен -->
<form> <!-- без action: отправка на текущий URL -->
```

action работает в паре с method, который указывает способ отправки:

* `get` - данные подшиваются к URL в виде query-параметров `/notes/?q=отчёт&date_from=2026-12-01`. Страницу можно добавить в закладки, поделиться ссылкой с уже применённым фильтром, кнопка "назад" работает предсказуемо. Правильный выбор для фильтров и поиска.
* `post` - данные уходят в теле запроса, URL чистый. Используется для всего, что меняет состояние: создание записи, удаление, авторизация. Обязательно ставить `{% csrf_token %}`.

### **cleaned_data**

`cleaned_data` - это обычный Python-словарь, который Django создаёт автоматически после успешной валидации формы. Он не встроен в язык - это атрибут экземпляра формы, который появляется в результате вызова `is_valid()`. 

Механика:

* Данные передаются в форму (form = NoteFilterForm(request.GET))
* Вызывается `form.is_valid()` - она запускает валидацию каждого поля
* Каждое поле проходит свой метод `clean()`: из сырых строк (request.GET всегда возвращает строки) данные конвертируются в правильные типы и очищаются. Строка "2026-12-12" становится `datetime.date`, обрезаются лишние пробелы у CharField обрезаются и т.д.
* Результат складывается в словарь `form.cleaned_data`, где ключи - имена полей, а значения - уже приведённые к нужным типам объекты.

```Python
def note_list(request):
  form = NoteFilterForm(request.GET)
  qs = Note.objects.all()
  if form.is_valid():  # здесь появляется cleaned_data
    qs = form.filter_qs(qs)  # здесь происходит обращение к cleaned data
```

### **ORM**

ExpressionWrapper - обёртка для ORM-выражений, позволяющая явно указать тип возвращаемого значения (output_field) для сложных выражений, использовать арифметику и функции в annotate, filter, update. Это способ подсказать Django тип результата сложного выражения для безопасного использования в ORM-запросе. Использовать при арифметике над полями; в выражениях, где Django не угадывает тип результата; при работе с датами и интервалами; сложные формулы в annotate и update

```Python
from django.db.models import ExpressionWrapper, F, FloatField

ExpressionWrapper(
  F('price') * F('quantity'),
  output_field=FloatField()
)
```

Подсчёт общей стоимости

```Python
from django.db.models import F, ExpressionWrapper, FloatField

products = Product.objects.annotate(
  total=ExpressionWrapper(
    F('price') * F('quantity'),
    output_field=FloatField()
  )
)
```

Подсчёт количества постов с тегом "Новости"

```Python
Post.objects.filter(tags__name="новости").count()
```

Подсчёт количества постов с текстом более 200 символов

```Python
Post.objects.aggregate(
  long_posts=Sum(
    Case(
      When(text__length__gt=200, then=Value(1)),
      default=Value(0),
      output_field=IntegerField()
    )
  )
)
```

Метод aggregate используется для выполнения агрегатных функций (Count, Sum, Avg, Max, Min) над всем QuerySet, а не по каждому объекту, как annotate.

annotate добавляет данные к каждому объекту и возвращает QS, aggregate сводит данные по всем объектам и возвращает dict.

aggretate агрегирует данные по всему набору (QS), annotate добавляет данные к каждому объекту (QS)

**Назначить категорию постам в зависимости от длины текста:**

```Python
posts = Post.objects.annotate(
  text_length=Length('text'),
  category=Case(
    When(text_length__lt=50, then=Value('короткий')),
    When(text_length__gt=200, then=Value('длинный')),
    When(text_length__gte=50, then=Value('средний')),
    default=Value('неопределено'),
    output_field=CharField()
  )
)
```

**Средняя длина текста всех постов + максимальный ID + сумма всех просмотров**

```Python
from django.db.models import Avg, Max, Sum
from django.db.models.functions import Length

Post.objects.annotate(length=Length('text')).aggregate(avg_length=Avg('length'))

Post.objects.aggregate(max_id=Max('id'))

Post.objects.aggregate(total_views=Sum('views'))
```

**Количество постов со словом "важно":**

```Python
from django.db.models import Sum, Case, When, IntegerField

Post.objects.aggregate(
  important_count=Sum(
    Case(
      When(text__icontains="Важно", then=Value(1)),
      default=Value(0),
      output_field=IntegerField()
    )
  )
)
```

##### **Условный подсчёт**

```Python
from django.db.models import IntegerField

Post.objects.annotate(
  important=Case(
    When(text__icontains='важно', then=Value(1)),
    default=Value(0),
    output_field=IntegerField()
  )
)
```

##### **Добавить статус посту по длине текста**

```Python
from django.db.models import Case, When, Value, CharField
from django.db.models.functions import Length

Post.objects.annotate(
  text_length=Length('text'),
  status=Case(
    When(text_length__gt=100, then=Value('длинный')),
    When(text_length__gt=0, then=Value('короткий')),
    default=Value('пустой'),
    output_field=CharField()  # тип выходного значения
  )
)
```

### **delete()**

Метод delete у объекта модели позволяет удалить одну конкретную запись из БД

```Python
instance.delete()

post = Post.objects.get(id=2)
post.delete()
```

При вызове delete:

1. pre_delete сигнал - вызывается перед удалением (можно выполнять подготовительные действия)
2. Удаление из базы - выполняется SQL-запрос DELETE
3. Удаление связанных объектов - обрабатывается в соответствии с on_delete (ForeignKey)
4. post_delete сигнал - вызывается после удаления (например, для очистки кэша)

Метод delete у QS используется для массового удаления объектов, удовлетворяющих определённым условиям.

```Python
MyModel.objects.filter(<conditions>).delete()

Post.objects.filter(id=3).delete()  # Удаление всех записей одним SQL-запросом без предварительного извлечения объектов из БД.
```

При вызове QS.delete():

1. Django формирует SQL DELETE запрос на основе фильтра
2. Для каждого удаляемого объекта вызываются сигналы pre_delete и post_delete
3. Метод возвращает кортеж `(количество_удалённых_объектов, {'app.ModelName': count})`.

```Python
deleted_count, deleted_details = Post.objects.filter(text__contains='черновик').delete()
print(deleted_count)  # Общее число удалённых объектов
print(deleted_details)  # Детализация по типам моделей
```

### **exists()**

exists оптимизирует sql-запрос. Вместо поиска по всем полям и подсчёта количества строк во всей таблице, БД просто ищет первую попавшуюся запись и возвращает True или False. В отличие от обычного if queryset, метод exists() не кэширует результаты и не создаёт объекты Python для каждой строки

Правильный вариант использования:

```Python
if Post.objects.filter(title='some').exists():
```

Расширенный пример

```Python
def check_category(slug_to_check):
  category_is_here = CategoryProducts.objects.filter(slug=slug_to_check).exists()

  if category_is_here:
    print(f"Категория со слагом '{slug_to_check}' уже создана.")
  else:
    print(f"Путь свободен, категории '{slug_to_check}' ещё нет.")
```

**ORM**

Пример использования операторов ORM при выборке значений из диапазона:

```Python
# Shell

from app.models import CategoryProduct

search_item = CategoryProduct.objects.filter(created__gte=datetime.date(2025, 1, 10), created__lte=datetime.date(2025, 1, 30))
```

Комбинация filter + exclude

```Python
Person.objects.filter(name='Alex').exclude(age=40)
```

QuerySet - ленивый итерируемый объект, который можно обрабатывать, как список. Это объект, который откладывает выполнение запроса до тех пор, пока не потребуется фактический результат. Особенности QuerySet:

1. Ленивость. Запрос к БД выполняется только при обращении к данным
2. Итерируемость. Можно использовать в цикле for
3. Индексируемость. Можно обращаться к элементам по индексу
4. Срезы. Можно получить подмножество объектов
5. Цепочки методов. Можно строить сложные запросы (.fiter().order_by())
6. Кэширование. При повторном обращении к тем же данным QS может использовать кэш

Пример: при каждом обращении к индексу выполняется отдельный SQL-запрос (с LIMIT и OFFSET)

```Python
post = Post.objects.all()[0]
```

### **create()**

Метод create менеджера objects позволяет создать и сразу сохранить объект в БД

```Python
Post.objects.create(text='Текст поста')

# objects - менеджер для работы с моделями
```

Алгоритм:

1. Создаётся экземпляр модели на основе переданных аргументов
2. Выполняется валидация (обязательные поля, типы данных, пользовательские валидаторы)
3. Вызывается метод clean (если определён)
4. Выполняется сохранение объекта в БД (вставка записи)
5. Возвращается готовый объект

### **save()**

Метод save() используется для сохранения уже созданного экземпляра модели. Используется как для создания новой записи, так и для обновления существующей.

```Python
object.save(
  force_insert=False,  # Вставка даже при наличии ID (по умолчанию False)
  force_update=False,  # Принудительное обновление (по умолчанию False)
  using=None,  # имя БД (если используется несколько)
  update_fields=None  # список конкретных полей для обновления
)
```

Алгоритм:

1. Валидация данных. Проверка всех полей на соответствие типам, ограничениям, валидаторам
2. Вызов clean. Дополнительная проверка валидации, если она определена в моделе
3. Сигналы pre_save. Отправляются перед сохранением - можно использовать для модификации данных
4. Сохранение в базу. Выполняется insert или update в зависимости от того, есть ли id
5. Сигналы post_save. Отправляются после сохранения - полезно для выполнения действий "по завершению"\

save() обновляет все поля объекта в базе, даже если изменилось только одно.

save(update_fields=['title']) - обновление конкретных полей

### **update()**

update() обновляет одну или несколько записей в БД без предварительного извлечения объектов.

```Python
MyModel.objects.filter(<conditions>).update(<field>=<value>)

MyModel.objects.filter(pk__in=[2, 4, 6]).update(text="Unknown")
```

update фильтрует объекты по условиям (filter()), генерирует SQL-запрос `UPDATE...WHERE`, обновляет данные напрямую в БД (без создания экземпляров модели), возвращает количество обновлённых строк. Важно: не вызывает сигналов pre_save и post_save, валидация модели (clean()) не выполняется, используется только при уверенности в корректности данных.

### **get_or_create()**

```Python
obj, created = Model.objects.get_or_create(defaults=None, **kwargs)
```

* kwargs - поля, по которым ищется объект
* defaults - словарь с полями, которые будут использованы при создании нового объекта (если не найден). Это словарь значений для полей, которые не участвуют в поиске. Он нужен, чтобы при создании объекта сразу задать дополнительные поля. defaults не влияет на поиск: Django ищет только по kwargs, а defaults использует только если нужно создать новую запись. Если объект найден, defaults игнорируется, если создания - значения сохраняются.
* ```

  ```

### **update_or_create()**

Метод update_or_create позволяет найти объект по заданным полям и обновить его, либо создать, если не найден. Удобен для "Обновить или добавить" сценариев

```Python
obj, created = Model.objects.update_or_create(
  defaults={...},
  **kwargs
)
```

Пример (если объект по pk=1 найден, заголовок обновится)

```Python
post, created = Model.objects.update_or_create(
  pk=1,
  defaults={'title': 'New title'}
)
```

### **bulk_create()**

Метод bulk_create позволяет одновременно создать много объектов, используя один SQL-запрос. Это значительно быстрее вызова save() или create() в цикле.

Нюансы: не вызывает save для каждого объекта, сигналы pre_save и post_save не срабатывают, не выполняется валидация.

```Python
Model.objects.bulk_create([obj1, obj2, ...])
```

Пример

```Python
posts = [
  Post(text='Zap. 1'),
  Post(text='Zap. 2'),
  Post(text='Zap. 3'),
]

Post.objects.bulk_create(posts)
```

### get_absolute_url()

Метод возвращает URL конкретного объекта. Полезен при использовании DetailView или при создании ссылки в шаблонах. Рекомендуется использовать в связке с CBV (классами представлений), в таком случае Django сам будет находить путь к объекту.

```Python
class Person(models.Model):
  ...

  def get_absolute_url(self):
    return f"/person/{self.pk}/"
```

Более надежный способ - через reverse()

```Python
from django.urls import reverse

class Person(models.Model):
  ...

  def get_absolute_url(self):
    return reverse('person-detail', kwargs={'pk': self.pk})  # path('person/<int:pk>/', views.person, name='person-detail')
```

Пример:

urls

```Python
urlpatterns = [
  path('articles/<slug:slug>/', views.ArticleDetail.as_view(), name='article_detail')
]
```

models

```Python
from django.urls import reverse

class Article(models.Model):
  title = models.CharField(max_length=200)
  slug = models.SlugField(unique=True)

  def get_absolute_url(self):
    return reverse('article_detail', kwargs={'slug': self.slug})
```

template

```Python
<a href="{{ article.get_absolute_url }}">{{ article.title }}</a>d
```

### clean()

Кастомная валидация объекта. Метод clean() позволяет реализовать собственные правила валидации на уровне модели. Это особенно полезно, когда нужно проверить взаимосвязь нескольких полей или применить логику, которую нельзя описать в параметрах самих полей. clean() вызывается вручную, но автоматически запускается внутри full_clean() и в админке при сохранении объектов

```Python
class Event(models.Model):
  title = models.CharField(max_length=100)
  start_date = models.DateField()
  end_date = models.DateField()

  def clean(self):
    # Проверка: дата окончания не раньше даты начала
    if self.end_date < self.start_date:
      raise ValidationError('Дата окончания не может быть раньше даты начала')
```

### full_clean()

Проверка всех полей модели. Запускает валидацию всех полей модели, вызывает метод clean (при наличии), поднимает исключение ValidationError (при ошибке). Для валидации данных перед сохранением через формы или админку лучше использовать full_clean() - он запускает все встроенные и кастомные проверки.

```Python
person = Person(first_name='', last_name='Smith')
person.full_clean()  # Выбросит ValidationError, если first_name пустой
```

### save()

Переопределения сохранения. Вызывается при сохранении объекта в БД. Используют для переопределения поведения ДО/ПОСЛЕ сохранения

```Python
class Article(models.Model):
  title = models.CharField(max_length=200)
  slug = models.SlugField(unique=True, blank=True)

  def save(self, *args, **kwargs):
    if not self.slug:
      self.slug = slugify(self.title)
    super().save(*args, **kwargs)  # важно вызывать super().save(), иначе объект не сохранится
```

### delete()

Переопределение поведения удаления: добавление дополнительный действий, например, логирование, удаление файлов и т.д.

```Python
class File(models.Model):
  name = models.CharField(max_length=100)
  file = models.FileField(upload_to='uploads/')

  def delete(self, *args, **kwargs):
    self.file.delete(save=False)  # удаляем физический файл
    super().delete(*args, **kwargs)
```

Django - высокоуровневый веб-фреймворк на языке Python, предназначенный для быстрого создания надёжных и масштабируемых веб-приложений. Он помогает разработчикам создавать сайты и веб-сервисы без необходимости писать всё с нуля.

Фреймворк - набор инструментов и библиотек, помогающих решать типичные задачи при создании веб-приложений:

* Обработка запросов и маршрутизация URL
* Работа с базой данных
* Создание HTML-шаблонов
* Формы и валидация данных
* Аутентификация пользователей
* Панель администратора

Преимущества:

* Скорость разработки
* Безопасность - встроенная защита от SQL-инъекций, XSS, CSRF и т.д.
* Масштабируемость - используется в крупных проектах с миллионами пользователей
* Админ-панель - автоматическое создание интерфейса управления данными
* Гибкость - поддержка API, кастомных моделей, приложений и т.д.

Подходит для: лендингов, сайтов-визиток, CRM, CMS, блогов, новостных порталов, внутренних панелей, интернет-магазинов, REST API для мобильных приложений, интерфейсы для Data Science / аналитики.

Архитектура Django – MTV:

* Model - описание данных и логики БД
* Template - отвечает за HTML-шаблоны и отображение
* View - содержит логику обработки запросов

Возможности:

* Создание веб-сайтов с динамическим контентом
* Работа с БД через ORM (без SQL)
* Генерация HTML-страниц через шаблоны
* Создание REST API через DRF
* Обработка форм и загрузка файлов
* Регистрация пользователей и аутентификация
* Управление проектом через админку

Файлы

* `manage.py` - главный управляющий скрипт. Используется для запуска сервера, миграций и других команд. Входная точка. Командная утилити для управления Django-проектом. Обёртывает `django-admin` и передаёт ему настройки проекта. Помогает запускать сервер, создавать/применять миграции, создавать суперпользователя, открывтть Django shell. Знает, где лежат настройки (settings.py) и подключает их при каждом запуске. Используется для управления проектом через команды.
* `settings.py` - файл с настройками проекта (БД, приложения, локализация)
* `urls.py` - маршруты проекта: какие адреса обрабатываются какими функциями
* `asgi.py` и `wsgi.py` - файлы для запуска сервера в разных режимах (production/development)

Django ORM позволяет работать с базой без написания SQL

Админка - удобный интерфейс для управления данными

Представление (View) - это функция или класс в Django, принимающая HTTP-запрос и возвращающая HTTP-ответ. Это "мозг" обработки запросов. Функция получает объект запроса (request) и возвращает объект HttpResponse.

ModelForm - специальный класс Django, который автоматически создаёт HTML-форму на основе модели. Он упрощает работу: избавляет от необходимости ручного создания каждого поля формы.

## **Модели**

Модель – Python-класс, описывающий стуктуру таблицы в БД. Django использует ORM (Object-Relational Mapping), чтобы автоматически Python-код в SQL-команды. Moдель наследуется от django.db.models.Model, который описыватет структуру данных, хранящихся в БД вашего приложения. Каждая модель представляет собой таблицу в БД, а атрибуты модели соответствуют столбцам этой таблицы. Модели определяют поля, типы данных, ограничения и связи с другими моделями.

В моделе поле определяет атрибут объекта модели и столбец в соответствующей таблице базы. Поле описывает один из параметров, характеризующих сущность, которую представляет модель. Основные характеристики поля: тип данных, имя, параметры. Аспекты полей:

* тип столбца
* веб-компонент (вид ввода) - поле порождает веб-компонент (текстареа и тд) при использовании в админ-панели или при создании форм, Django генерирует его автоматически
* требования к валидации (clean_<field_name>)

Мета-классы позволяют задать дополнительные настройки для модели (принцип сортировки записей, нейминг таблиц, отображение в админке)

```Python
    class Meta:
        # Кастомизация названия таблицы в базе
        db_table = 'custom_table_name'
  
        # Указать приложение, к которому относится модель
        app_label = 'users'
  
        # Параметр получения последней записи (для .latest() и .earliest())
        get_latest_by = 'created_at'
  
        # Ограничение (на добавление людей с одинаковым именем и фамилией)
        constraints = [
            models.UniqueConstraint(
                fields=['first_name', 'last_name'],
                name='unique_full_name'
            ),
        ]  # аналог unique_together, который не используется после 4.2 версии Django
  
        # Ускорение выборки по определённм полям
        indexes = [
            models.Index(fields=['last_name']),
        ]
  
        # Дополнительные права для объектов модели
        permissions = [
            ("can_moderate", "Может модерировать записи"),
        ]
  
        # Абстрактная модель не создаёт свою таблицу в БД, но может быть унаследована другими моделями
        # (можно вынести create_at и updated_at в базовую абстрактную модель)
        abstract = True
  
        # Не создаёт новую таблицу, использует таблицу-родителя.
        # Необходимо для изменения поведения модели (сортировка или добавление методов без мутирования оригинала)
        proxy = True
```

Пример с Proxy

```Python
class PersonProxy(Person):
  class Meta:
    proxy = True
    ordering = ['last_name']
```
