from django import forms
from django.core.exceptions import ValidationError


class FeedbackForm(forms.Form):
    name = forms.CharField(widget=forms.TextInput, label="Имя", attrs={'placeholder': 'Введите имя', 'class': 'fb-name'})
    email = forms.EmailField(widget=forms.EmailField, label="Email")
    message = forms.CharField(widget=forms.Textarea, label="Сообщение")
    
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