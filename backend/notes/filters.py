import django_filters

from datetime import date
from django.db.models import Q
from .models import Note, Book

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
        if not value:
            return queryset
        return queryset.filter(author__name__icontains=value)  # value - то, что ввёл пользователь
        
    