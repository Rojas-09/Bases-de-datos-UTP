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
                "emailUsuario": "nuevo@correo.com",
                "nombresUsuario": "Nuevo Usuario",
                "password": "123",
                "password2": "123",
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Usuario.objects.filter(emailUsuario="nuevo@correo.com").exists())

    def test_registro_rechaza_passwords_distintas(self):
        response = self.client.post(
            reverse("registrarse"),
            data={
                "emailUsuario": "mismatch@correo.com",
                "nombresUsuario": "Usuario Mismatch",
                "password": "ClaveSegura123!",
                "password2": "OtraClave123!",
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Las contraseñas no coinciden.")
        self.assertFalse(Usuario.objects.filter(emailUsuario="mismatch@correo.com").exists())

    def test_login_exitoso_redirige_home_y_autentica_usuario(self):
        response = self.client.post(
            reverse("login"),
            data={
                "email": self.user.emailUsuario,
                "password": "ClaveSegura123!",
            },
        )

        self.assertRedirects(response, reverse("home"))
        self.assertEqual(self.client.session.get("_auth_user_id"), self.user.pk)

    def test_registro_exitoso_crea_usuario_y_redirige_login(self):
        response = self.client.post(
            reverse("registrarse"),
            data={
                "emailUsuario": "nuevo@correo.com",
                "nombresUsuario": "Nuevo Registro",
                "password": "ClaveUltraSegura123!",
                "password2": "ClaveUltraSegura123!",
            },
        )

        self.assertRedirects(response, reverse("login"))
        self.assertTrue(Usuario.objects.filter(emailUsuario="nuevo@correo.com").exists())
