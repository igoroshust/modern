from django import forms
from django.contrib.auth.models import User
from django.db.models import Q

from .models import Note


class NoteFilterForm(forms.Form):
    q = forms.CharField(required=False, label="Поиск")
    date_from = forms.DateField(
        required=False,
        label="С даты",
        widget=forms.DateInput(attrs={"type": "date"})  # нативный календарь браузера
    )
    
    date_to = forms.DateField(
        required=False,
        label="По дате",
        widget=forms.DateInput(attrs={"type": "date"})
    )
    
    def filter_qs(self, qs):
        """Применение только заполненных фильтров к QS"""
        q = self.cleaned_data.get("q")
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(body__icontains=q))
            
        if self.cleaned_data.get("date_from"):
            qs = qs.filter(created_at__date__gte=self.cleaned_data["date_from"])
        if self.cleaned_data.get("date_to"):
            qs = qs.filter(created_at__date__lte=self.cleaned_data["date_to"])
            
        return qs


class NoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = ['title', 'body']
        
        
class RegisterForm(forms.ModelForm):
    """Регистрация"""
    
    password = forms.CharField(widget=forms.PasswordInput, label="Пароль")
    password_confirm = forms.CharField(widget=forms.PasswordInput, label="Подтверждение пароля")
    
    class Meta:
        model = User
        fields = ("username", "email", "password")
        
    def clean_email(self):
        email = self.cleaned_data.get("email")
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Такой email уже существует")
        return email
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")
        
        if password and password_confirm and password != password_confirm:
            raise forms.ValidationError("Пароли не совпадают")
        return cleaned_data