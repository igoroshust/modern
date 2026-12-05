from django.contrib import admin
from django.urls import path, include
from notes.views import login_view, register_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('notes/', include('notes.urls')),
    
    # users
    path('users/login/', login_view, name='login'),
    path('users/register/', register_view, name='register'),
]
