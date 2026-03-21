from django import forms


class ContactoForm(forms.Form):
    nombre = forms.CharField(
        label="Nombre",
        max_length=100,
        required=True,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Tu nombre",
            }
        ),
    )
    correo = forms.EmailField(
        label="Correo electrónico",
        required=True,
        widget=forms.EmailInput(
            attrs={
                "class": "form-control",
                "placeholder": "tu_correo@ejemplo.com",
            }
        ),
    )
    asunto = forms.CharField(
        label="Asunto",
        max_length=150,
        required=True,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Asunto del mensaje",
            }
        ),
    )
    mensaje = forms.CharField(
        label="Mensaje",
        required=True,
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "placeholder": "Escribe tu mensaje",
                "rows": 5,
            }
        ),
    )
