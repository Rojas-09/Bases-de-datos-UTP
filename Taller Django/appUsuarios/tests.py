from django.test import TestCase
from django.urls import reverse

from .models import Usuario


class AuthFlowTests(TestCase):
    def setUp(self):
        self.user = Usuario.objects.create_user(
            emailUsuario="cliente@correo.com",
            nombresUsuario="Cliente Demo",
            password="ClaveSegura123!",
        )

    def test_registro_template_usa_url_login_valida(self):
        response = self.client.get(reverse("registrarse"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse("login"))

    def test_logout_requiere_post(self):
        self.client.login(username=self.user.emailUsuario, password="ClaveSegura123!")
        response = self.client.get(reverse("logout"))
        self.assertEqual(response.status_code, 405)

    def test_registro_rechaza_password_debil(self):
        response = self.client.post(
            reverse("registrarse"),
            data={
                "email": "nuevo@correo.com",
                "nombres": "Nuevo Usuario",
                "password": "123",
                "password2": "123",
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Usuario.objects.filter(emailUsuario="nuevo@correo.com").exists())
