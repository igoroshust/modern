from django.contrib import admin
from .models import Note, Author, Book


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_at')  # колонки таблицы
    list_filter = ('created_at',)  # боковые фильтры
    search_fields = ('title', 'content')  # поле поиска по указанным полям

@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('name',)  # колонки таблицы
    list_filter = ('name',)  # боковые фильтры
    search_fields = ('name',)  # поле поиска по указанным полям

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'rating', 'is_published')  # колонки таблицы
    list_filter = ('title', 'author',)  # боковые фильтры
    search_fields = ('title', 'author', 'rating')  # поле поиска по указанным полям