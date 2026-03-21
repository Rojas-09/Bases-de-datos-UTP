from django.urls import path
from . import views

urlpatterns = [
    path("login/", views.login, name="login"),
    path("logout/", views.logout, name="logout"),
    path("registrarse/", views.registrarse, name="registrarse"),
    path("cambiar-password/", views.cambiar_password, name="cambiar_password"),
]
