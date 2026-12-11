# **1) Простой фильтр**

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
