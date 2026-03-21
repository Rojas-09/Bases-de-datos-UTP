from django.shortcuts import render


def home(request):
    """Vista de la página de inicio."""
    context = {
        "titulo": "Bienvenido al Supermercado",
    }
    return render(request, "core/home.html", context)
