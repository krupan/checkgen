# checks/urls.py
from django.urls import path

from . import views

urlpatterns = [
    path('', views.generate_check, name='generate_check'),
]

