# Форма регистрации

```Python
from django import forms
from django.contib.auth.models import User

from .models import Note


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
```

# Представление регистрации

```Python
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.models import User

from .forms import NoteForm, RegisterForm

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



# С использованием UserCreationForm
from django.contrib.auth.forms import UserCreationForm

def register_view(request):
  if request.method == "POST":
    form = UserCreationForm(request.POST)
    if form.is_valid():
      user = form.save()
      login(request, user)
      return redirect("home")
  else:
    form = UserCreationForm()
  return render(request, "users/register.html", {"form": form})
```

# Представление авторизации

```Python
# Авторизация
def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("home")
    else:
        form = AuthenticationForm()
    return render(request, "users/login.html", {"form": form})
```

### Шаблон регистрации (users/register.html)

```Python
<h2>Регистрация</h2>
<form action="" method="post">
	{% csrf_token %}
	{{ form.as_p }}
	<button type="submit">Зарегистрироваться</button>
</form>
```

### Шаблон авторизации (users/login.html)

```Python
<h2>Авторизация</h2>
<form action="" method="post">
	{% csrf_token %}
	{{ form.as_p }}
	<button type="submit">Войти</button>
</form>
```

### Подключение маршрутов (backend/urls.py)

```Python
from notes.views import login_view, register_view

urlpatterns = [
    # users
    path('users/login/', login_view, name='login'),
    path('users/register/', register_view, name='register'),
]
```
