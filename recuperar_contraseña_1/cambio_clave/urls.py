from django.urls import path
from . import views

urlpatterns = [
    path('', views.recuperar_contraseña, name='recuperar_contraseña'),
]