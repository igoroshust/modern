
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
