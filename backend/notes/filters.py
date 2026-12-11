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