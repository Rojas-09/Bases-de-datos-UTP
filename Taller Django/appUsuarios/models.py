from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
)
from django.db import models


class UsuarioManager(BaseUserManager):
    """Manager personalizado para el modelo Usuario (login por email)."""

    def create_user(self, emailUsuario, nombresUsuario, password=None, **extra_fields):
        if not emailUsuario:
            raise ValueError("El email es obligatorio")
        emailUsuario = self.normalize_email(emailUsuario)
        user = self.model(
            emailUsuario=emailUsuario, nombresUsuario=nombresUsuario, **extra_fields
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(
        self, emailUsuario, nombresUsuario, password=None, **extra_fields
    ):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(emailUsuario, nombresUsuario, password, **extra_fields)


class Usuario(AbstractBaseUser, PermissionsMixin):
    """Modelo de usuario personalizado basado en el diagrama de la BD."""

    TIPO_CHOICES = [
        ("admin", "Administrador"),
        ("clien", "Cliente"),
    ]

    emailUsuario = models.EmailField(
        max_length=100,
        primary_key=True,
        verbose_name="Correo electrónico",
    )
    nombresUsuario = models.CharField(max_length=100, verbose_name="Nombres")
    tipoUsuario = models.CharField(
        max_length=5,
        choices=TIPO_CHOICES,
        default="clien",
        verbose_name="Tipo de usuario",
    )

    # Campos requeridos por Django para el admin
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = UsuarioManager()

    USERNAME_FIELD = "emailUsuario"
    REQUIRED_FIELDS = ["nombresUsuario"]

    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"

    def __str__(self):
        return f"{self.nombresUsuario} ({self.emailUsuario})"
