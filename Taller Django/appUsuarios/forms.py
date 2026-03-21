from django import forms
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from .models import Usuario


class RegistroUsuarioForm(forms.ModelForm):
    password = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput(
            attrs={"class": "form-control", "id": "password", "autocomplete": "new-password"}
        ),
    )
    password2 = forms.CharField(
        label="Confirmar contraseña",
        widget=forms.PasswordInput(
            attrs={"class": "form-control", "id": "password2", "autocomplete": "new-password"}
        ),
    )

    class Meta:
        model = Usuario
        fields = ["emailUsuario", "nombresUsuario"]
        widgets = {
            "emailUsuario": forms.EmailInput(
                attrs={"class": "form-control", "id": "emailUsuario", "autocomplete": "email"}
            ),
            "nombresUsuario": forms.TextInput(
                attrs={"class": "form-control", "id": "nombresUsuario", "autocomplete": "name"}
            ),
        }

    def clean_emailUsuario(self):
        email = self.cleaned_data.get("emailUsuario")
        if email and Usuario.objects.filter(emailUsuario=email).exists():
            raise ValidationError("El correo ya está registrado.")
        return email

    def clean_password(self):
        password = self.cleaned_data.get("password")
        email = self.cleaned_data.get("emailUsuario")
        nombres = self.cleaned_data.get("nombresUsuario")
        if password:
            provisional_user = Usuario(emailUsuario=email or "", nombresUsuario=nombres or "")
            validate_password(password, user=provisional_user)
        return password

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password2 = cleaned_data.get("password2")
        if password and password2 and password != password2:
            raise ValidationError("Las contraseñas no coinciden.")
        return cleaned_data

    def save(self, commit=True):
        return Usuario.objects.create_user(
            emailUsuario=self.cleaned_data["emailUsuario"],
            nombresUsuario=self.cleaned_data["nombresUsuario"],
            password=self.cleaned_data["password"],
        )
