from django.conf import settings
from django.contrib import messages
from django.core.mail import BadHeaderError
from django.core.mail import EmailMessage
from django.shortcuts import redirect, render
from django.template.loader import render_to_string

from .forms import ContactoForm


def home(request):
    """Vista de la página de inicio."""
    context = {
        "titulo": "Bienvenido al Supermercado",
    }
    return render(request, "core/home.html", context)


def contacto(request):
    """Vista de contacto para envío de correos."""
    if request.method == "POST":
        form = ContactoForm(request.POST)
        if form.is_valid():
            contexto_email = {
                "nombre": form.cleaned_data["nombre"],
                "correo": form.cleaned_data["correo"],
                "asunto": form.cleaned_data["asunto"],
                "mensaje": form.cleaned_data["mensaje"],
            }
            cuerpo = render_to_string("core/emails/contacto_email.txt", contexto_email)

            try:
                email = EmailMessage(
                    subject=f"Contacto Web: {contexto_email['asunto']}",
                    body=cuerpo,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[settings.DEFAULT_FROM_EMAIL],
                    reply_to=[contexto_email["correo"]],
                )
                email.send()
                messages.success(request, "Tu mensaje fue enviado correctamente.")
                return redirect("contacto")
            except (BadHeaderError, ValueError):
                messages.error(
                    request,
                    "Ocurrió un error al enviar tu mensaje. Inténtalo de nuevo.",
                )
        else:
            messages.error(request, "Por favor corrige los errores del formulario.")
    else:
        form = ContactoForm()

    return render(request, "core/contacto.html", {"form": form})
