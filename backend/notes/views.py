from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods
from django.views.generic import ListView
from django.core.paginator import Paginator
from django.http import HttpResponse, HttpResponseRedirect

from django.contrib.auth import login, logout
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm

from django.db.models import Q

from .models import Note, Book
from .filters import filter_notes, BookFilter
from .forms import NoteForm, RegisterForm, NoteFilterForm


class NoteListView(ListView):
    model = Note
    template_name = "notes/index.html"
    context_object_name = "notes"
    paginate_by = 10
    
    SORT_MAP = {"new": "-created_at", "old": "created_at", "title": "title"}
    
    def setup(self, request, *args, **kwargs):
        """Вызывается первым при обработке запроса (до проверки прав/qs/рендеринга)"""
        super().setup(request, *args, **kwargs)
        self.filter_form = NoteFilterForm(request.GET)
        
    def get_queryset(self):
        """Список объектов, передаваемых на страницу"""
        qs = super().get_queryset()
        if self.filter_form.is_valid():
            qs = self.filter_form.filter_qs(qs)
        return qs.order_by("-created_at")

    def get_ordering(self):
        """Строка сортировки qs"""
        # ListView применяет данный код поверх get_queryset()
        return self.SORT_MAP.get(self.request.GET.get("sort"), "-created_at")
    
    def get_context_data(self, **kwargs):
        """Финальный метод перед рендерингом: собирает словарь, передаваемый в шаблон"""
        ctx = super().get_context_data(**kwargs)
        ctx["form"] = self.filter_form
        return ctx

# Регистрация
def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data["username"],
                email=form.cleaned_data["email"],
                password=form.cleaned_data["password"],
            )
            login(request, user)  # авторизация после регистрации
            return redirect("notes_list")

    else:
        form = RegisterForm()
    return render(request, "users/register.html", {"form": form})


# Авторизация
def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("notes_list")
    else:
        form = AuthenticationForm()
    return render(request, "users/login.html", {"form": form})


# Выход из системы
def logout_view(request):
    logout(request)
    return redirect("notes_list")


# Удаление
@require_http_methods(["GET", "POST"])  # защита: разрешён только GET, POST
def note_delete(request, note_id):
    note = get_object_or_404(Note, pk=note_id)

    if request.method == "POST":
        note.delete()
        return redirect("notes_list")

    return render(request, "notes/confirm_delete.html", {"note": note})


# Создание записи
def note_create(request):
    if request.method == "POST":
        form = NoteForm(request.POST)
        if form.is_valid():  # Валидация данных
            form.save()
            return redirect("notes_list")  # Редирект после сохранения
    else:
        form = NoteForm()
    return render(
        request, "notes/form.html", {"form": form, "title": "Создать заметку"}
    )


# Редактирование записи
def note_edit(request, note_id):
    note = get_object_or_404(Note, pk=note_id)
    if request.method == "POST":
        # Связываем форму с объектом
        form = NoteForm(
            request.POST, instance=note
        )  # instance=note - форма заполняется текущими данными
        if form.is_valid():  # self.is_bound and not self.errors
            form.save()  # UPDATE в БД по note.id
            return redirect("note_detail", note_id=note.id)
    else:
        # Для GET-запроса форма заполняется текущими значениями note
        form = NoteForm(instance=note)
    return render(
        request, "notes/form.html", {"form": form, "title": "Редактирование записи"}
    )

def books_list(request):
    f = BookFilter(request.GET, queryset=Book.objects.select_related("author"))
    return render(request, "books/index.html", {"filter": f, "books": f.qs})


# def notes_list(request):
#     form = NoteFilterForm(request.GET)
#     notes = Note.objects.all()
#     if form.is_valid():
#         notes = form.filter_qs(notes)
#     return render(request, "notes/index.html", {"notes": notes, "form": form})

def notes_list(request):
    qs = filter_notes(Note.objects.all(), request.GET).order_by("-created_at")
    page_obj = Paginator(qs, 10).get_page(request.GET.get("page"))
    return render(request, "notes/index.html", {"page_obj": page_obj, "notes": page_obj})


# SORT_MAP = {
#     "new": "-created_at",
#     "old": "created_at",
#     "title": "title",
# }
# # Список всех заметок
# def notes_list(request):
#     qs = filter_notes(Note.objects.all(), request.GET)
#     ordering = SORT_MAP.get(request.GET.get("sort"), "-created_at")  # неизвестное -> дефолт
#     return render(request, "notes/index.html", {"notes": qs.order_by(ordering)})
    
    
# def notes_list(request):
#     notes = Note.objects.all()

#     q = request.GET.get("q", "").strip()  # ?q=django
#     if q:
#         notes = (
#             notes.annotate(
#                 relevance=Case(
#                     When(title__icontains=q, then=Value(2)),  # Заголовок (вес 2)
#                     When(body__icontains=q, then=Value(1)),  # Тело (вес 1)
#                     default=Value(0),
#                     output_field=IntegerField(),
#                 )
#             )
#             .filter(relevance__gt=0)
#             .order_by("-relevance", "-created_at")
#         )

#     notes = notes.order_by("-created_at")  # стабильный порядок для пагинации
#     return render(request, "notes/index.html", {"notes": notes, "q": q})

#     # html = '<h1>Список заметок</h1>'
#     # for note in notes:
#     #     html += f"<p><a href='/notes/{note.id}'>{note.title}</a></p>"
#     # return HttpResponse(html)


# Детальная страница одной заметки
def note_detail(request, note_id):
    note = get_object_or_404(
        Note, pk=note_id
    )  # получаем заметку по ID или возвращаем 404 (аналог Model.objects.get(...), но с обработкой ошибок)
    return render(
        request, "notes/detail.html", {"note": note}
    )  # render возвращает HTML-шаблон с данными

    # return HttpResponse(f"<h1>{note.title}</h1><p>{note.body}</p>")  # Возвращаем обычный HTML как текст
