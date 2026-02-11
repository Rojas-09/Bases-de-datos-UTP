from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import Usuario


@admin.register(Usuario)
class UsuarioAdmin(BaseUserAdmin):
    """Configuración del panel admin para el modelo Usuario personalizado."""

    list_display = ("emailUsuario", "nombresUsuario", "tipoUsuario", "is_active", "is_staff")
    list_filter = ("tipoUsuario", "is_active", "is_staff")
    search_fields = ("emailUsuario", "nombresUsuario")
    ordering = ("emailUsuario",)

    # Campos mostrados al EDITAR un usuario existente
    fieldsets = (
        (None, {"fields": ("emailUsuario", "password")}),
        ("Información personal", {"fields": ("nombresUsuario", "tipoUsuario")}),
        ("Permisos", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
    )

    # Campos mostrados al CREAR un usuario nuevo
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("emailUsuario", "nombresUsuario", "tipoUsuario", "password1", "password2"),
        }),
    )
