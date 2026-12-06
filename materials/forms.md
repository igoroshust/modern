### **1. Определение формы**

```Python
from django import forms
class ContactForm(forms.Form):
  name = forms.CharField(label='Ваше имя', max_length=100)
  email = forms.EmailField(label='Ваш email')
  message = forms.CharField(widget=forms.Textarea)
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
