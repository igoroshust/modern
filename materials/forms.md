

### **1. Определение формы**

```Python
from django import forms

class ContactForm(forms.Form):
  name = forms.CharField(label='Ваше имя', max_length=100)
  email = forms.EmailField(label='Ваш email')
  message = forms.CharField(widget=forms.Textarea)


class RegisterForm(forms.Form):
  username = forms.CharField(
    label = "Имя пользователя",
    max_length=50,
    initial="User123",
    help_text="Введите уникальное имя. Только буквы и цифры.",
  )
  email = forms.EmailField(label="Ваш email")
  password = forms.CharField(
    label="Пароль",
    widget=forms.PasswordInput,
    help_text="Минимум 8 символов",
  )
  confirm_password = forms.CharField(widget=forms.PasswordInput)

  def clean(self):
    cleaned_data = super().clean()
    password = cleaned_data.get("password")
    confirm_password = cleaned_data.get("confirm_password")

    if password and confirm_password and password != confirm_password:
      raise forms.ValidationError("Пароли не совпадают")

  def clean_username(self):
    username = self.cleaned_data["username"]
    if "@" in username:
      raise forms.ValidationError("Имя пользвоателя не может содержать @")
    return username
```

### **2. Обработка формы в представлении**

```Python
from django.shortcuts import render
from .forms import ContactForm

def contact(request):
  if request.method == "POST":
    form = ContactForm(request.POST)
    if form.is_valid():
      # Данные валидны, их можно обрабатывать
      name = form.cleaned_data["name"]
      email = form.cleaned_data["email"]
      message = form.cleaned_data["message"]

  else:
    form = ContactForm()
  return render(request, "contact.html", {"form": form})
```

3. Отображение формы в шаблоне

```Python
{{ form.as_p }} или {{ form }}
```


Кейсы

FeedbackForm

```Python
from django import forms
from django.core.exceptions import ValidationError

def validate_no_spaces(value):
  if " " in value:
    raise ValidationError("Имя пользователя не должно содержать пробелов")

class CustomTextInput(forms.TextInput):
  def __init__(self, *args, **kwargs):
    kwargs.setdefault("attrs", {})
    kwargs["attrs"]["class"] = "form-control"
    super().__init__(*args, **kwargs)

class FeedbackForm(forms.Form):
    name = forms.CharField(widget=forms.TextInput(attrs={'placeholder': 'Введите имя', 'class': 'fb-name'}), label="Имя")
    email = forms.EmailField(widget=forms.EmailField(validators=[validate_no_spaces]), label="Email")
    message = forms.CharField(widget=CustomTextInput(), label="Сообщение")
  
    def clean_message(self):
        message_data = self.cleaned_data.get("message")
      
        if len(ms) < 10:
            raise ValidationError("message не должно быть короче 10 символов")
        return message_data
  
    def clean_email(self):
        email_data = self.cleaned_data.get("email")
  
        if not email_data.endswith("@gmail.com"):
            raise ValidationError("email должен оканчиваться на @gmail.com")
        return email_data
```
