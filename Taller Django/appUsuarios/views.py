from django.contrib.auth import authenticate
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.decorators.http import require_POST

from .forms import RegistroUsuarioForm


def login(request):
    """Inicio de sesión."""
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")
        user = authenticate(request, username=email, password=password)
        if user is not None:
            auth_login(request, user)
            return redirect("home")
        else:
            messages.error(request, "Correo o contraseña incorrectos.")

    context = {
        "titulo": "Iniciar Sesión",
    }
    return render(request, "appUsuarios/login.html", context)


@login_required
@require_POST
def logout(request):
    """Cierre de sesión."""
    auth_logout(request)
    return redirect("home")


def registrarse(request):
    """Registro de nuevo usuario."""
    form = RegistroUsuarioForm(request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            form.save()
            messages.success(request, "Registro exitoso. Ahora puedes ingresar.")
            return redirect("login")

    context = {
        "titulo": "Registrarse",
        "form": form,
    }
    return render(request, "appUsuarios/registrarse.html", context)


@login_required
def cambiar_password(request):
    """Cambiar contraseña del usuario autenticado."""
    if request.method == "POST":
        actual = request.POST.get("password_actual")
        nueva = request.POST.get("password_nueva")
        nueva2 = request.POST.get("password_nueva2")

        if not request.user.check_password(actual):
            messages.error(request, "La contraseña actual es incorrecta.")
        elif nueva != nueva2:
            messages.error(request, "Las contraseñas nuevas no coinciden.")
        else:
            request.user.set_password(nueva)
            request.user.save()
            messages.success(request, "Contraseña actualizada correctamente.")
            return redirect("login")

    context = {
        "titulo": "Cambiar Contraseña",
    }
    return render(request, "appUsuarios/cambiar_password.html", context)
