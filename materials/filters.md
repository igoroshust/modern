### **1) Простой фильтр**

* Представление

```Python
# Список всех заметок
def notes_list(request):
    notes = Note.objects.all()
  
    q = request.GET.get("q", "").strip()  # ?q=django
    if q:
        notes = notes.filter(Q(title__icontains=q) | Q(body__icontains=q))
  
    notes = notes.order_by("-created_at")  # стабильный порядок для пагинации
    return render(request, "notes/index.html", {"notes": notes})
```

* Шаблон

```Python
{% extends 'base.html' %}

{% block content %}

<form method="get" class="mb-3 d-flex gap-2">
    <input type="search" name="q" value="{{ request.GET.q }}" class="form-control"
        placeholder="Поиск по заголовку и тексту">
    <button class="btn btn-primary">Найти</button>
    {% if request.GET.q %}
    <a href="{% url 'notes_list' %}" class="btn btn-outline-secondary">Сбросить</a>
    {% endif %}
</form>

{% if notes %}
<ul class="list-group">
    {% for note in notes %}
    <li class="list-group-item">
        <a href="{% url 'note_detail' note.id %}">{{ note.title }}</a>
    </li>
    {% endfor %}
</ul>
{% else %}
<p>Заметок пока нет</p>
{% endif %}

<a href="{% url 'note_create' %}" class="btn btn-success mb-3">➕ Добавить заметку</a>

{% endblock content %}
```

# **2) Простой поиск через фильтры**

filters.py

```Python
from datetime import date
from django.db.models import Q
from .models import Note

def parse_date(value):
  try:
    return date.fromisoformat(value)
  except (TypeError, ValueError):
    return None

def filter_notes(qs, params):
  q = params.get("q", "").strip()
  if q:
    qs = qs.filter(Q(title__icontains=q) | Q(body__icontains=q))

  date_from = parse_date(params.get("date_from"))
  date_to = parse_date(params.get("date_to"))

  if date_from:
    qs = qs.filter(created_at__date__gte=date_from)
  if date_to:
    qs = qs.filter(created_at__date__lte=date_to)

  return qs
```

views.py

```Python
SORT_MAP = {
  "new": "-created_at",
  "old": "created_at",
  "title": "title",
}

# Список всех заметок
def notes_list(request):
  qs = filter_notes(Note.objects.all(), request.GET)
  ordering = SORT_MAP.get(request.GET.get("sort"), "-created_at")  # неизвестное -> дефолт
  return render(request, "notes/index.html", {"notes": qs.order_by(ordering)})
```

### **3) Фильтр с помощью NoteFilterForm**

1. forms.py

```Python
from django.db.models import Q
from django import forms


class NoteFilterForm(forms.Form):
  q = forms.CharField(required=False, label="Поиск")
  date_from = forms.DateField(
    required=False,
    label="С даты",
    widget=forms.DateInput(attrs={"type": "date"})
  )
  date_to = forms.DateField(
    required=False,
    label="По дате",
    widget=forms.DateInput(attrs={"type": "date"})
  )

  def filter_qs(self, qs):
	q = self.cleaned_data.get("q")
  
    if q:
      qs = qs.filter(Q(title__icontains=q) | Q(body__icontains=q))

    if self.cleaned_data.get("date_from"):
      qs = qs.filter(created_at__date__gte=self.cleaned_data["date_from"])

    if self.cleaned_data.get("date_to"):
      qs = qs.filter(created_at__date__lte=self.cleaned_data["date_to"])

	return qs
```

2. views.py

```Python
from notes.filters import NoteFilterForm

def notes_list(self, request):
  form = NoteFilterForm(request.GET)
  notes = Note.objects.all()
  
  if form.is_valid():
  	notes = form.filter_qs(notes)
  
  return render(request, "notes/index.html", {"notes": notes, "form": form})
```

3. index.html

```HTML
<form method="get" class="row g-2 mb-3">
  {% for field in form %}
  	<div class="col-auto">
  		{{ field.label_tag }} <!-- <label for="id_date_from">С даты</label> -->
  		{{ field }} <!-- input type="text/date" name="q/date_from" -->
    </div>
  {% endfor %}

  <div class="col-auto">
    <button class="btn btn-primary">Применить</button>
  	{% if request.GET %}
  	<a href="{% url 'notes_list' %}">Сбросить</a>
    {% endif %}
  </div>
</form>
```


### **4) Промышленный фильтр (django_filters)**

Установка: `pip install django-filter`

Подключение: `'django_filters'`

1. filters.py

```Python
import django_filters
from notes.models import Book


class BookFilter(django_filters.FilterSet):
    # Свободный поиск по имени автора (кастомный метод)
    q = django_filters.CharFilter(method="filter_q", label="Автор")
  
    # Диапазон рейтинга: ?rating_min=3&rating_max=5
    rating_min = django_filters.NumberFilter(field_name="rating", lookup_expr="gte", label="Издано С")
    rating_max = django_filters.NumberFilter(field_name="rating", lookup_expr="lte", label="Издано ПО")
  
    # Булево: ?published=true
    published = django_filters.BooleanFilter(field_name="is_published", label="Опубликовано?")
  
    class Meta:
        model = Book
        fields = []  # Все фильтры объявлены явно
  
    def filter_q(self, queryset, name, value):
      	"""Переопределение метода фильтрации"""
      if not value:
        return queryset
      return queryset.filter(author__name__icontains=value)  # value - то, что ввёл пользователь
```

2. views.py

```Python
from .filters import BookFilter

def books_list(request):
  f = BookFilter(request.GET, queryset=Book.objects.select_related("author"))
  return render(request, "books/index.html", {"filter": f, "books": f.qs})
```

Принцип работы `BookFilter(request.GET, queryset=...)`:

* data (request.GET) - словарь пришедших значений. FilterSet перебирает свои фильтры и для каждого смотрит, есть ли в data ключ с его именем. Есть - применяет, нет - пропускает. Отсюда поведение в "фильтр в URL - фильтр применяется": `/books/?q=Толстой&rating_min=4`
* queryset - исходный набор записей, с которого фильтрация начинается.

Далее происходит так: `f.qs` - ленивое свойство, которое при первом обращении берёт исходный qs и по очереди прогоняет его через каждый сработавший фильтр:

```Python
qs = self.queryset

for name, filter_ in self.filters.items():
  value = self.form.cleaned_data.get(name)
  if value not in (None, ""):
    qs = filter_.filter(qs, value)  # или method="filter_q"
return qs
```

4. urls.py

```Python
from django.urls import path
from . import views

urlpatterns = [ 
  	path('books/', views.books_list, name='books_list'),
]
```

4. templates/books/index.html

```Python
<form method="get" class="row g-2 mb-3">
    {{ filter.form.as_div }}
    <div class="col-auto">
        <button class="btn btn-primary">Применить</button>
        {% if request.GET %}
            {% for book in books %}
                <p>{{ book.title }}</p>
            {% endfor %}
            <a href="{% url 'books_list' %}" class="btn btn-outline-secondary">Сбросить</a>
        {% endif %}
    </div>
</form>
```
