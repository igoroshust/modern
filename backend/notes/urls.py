from django.urls import path
from . import views

urlpatterns = [
    path('', views.notes_list, name='notes_list'),
    # path('', views.NoteListView.as_view(), name='notes_list'),
    path('<int:note_id>/', views.note_detail, name='note_detail'),  # '/notes/5/ => note_detail(request, note_id=5)
    path('create/', views.note_create, name='note_create'),
    path('books/', views.books_list, name='books_list'),
    path('<int:note_id>/edit/', views.note_edit, name='note_edit'),
    path('<int:note_id>/delete/', views.note_delete, name='note_delete'),
]