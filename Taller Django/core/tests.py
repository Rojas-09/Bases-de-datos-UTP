from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse


@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    DEFAULT_FROM_EMAIL="no-reply@test.com",
)
class ContactoViewTests(TestCase):
    def setUp(self):
        self.url = reverse("contacto")

    def test_get_contacto_retorna_200(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "core/contacto.html")

    def test_post_valido_envia_un_correo(self):
        response = self.client.post(
            self.url,
            data={
                "nombre": "Ana Pérez",
                "correo": "ana@correo.com",
                "asunto": "Consulta",
                "mensaje": "Necesito información sobre un producto.",
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertRedirects(response, self.url)
        self.assertEqual(len(mail.outbox), 1)
        self.assertContains(response, "Tu mensaje fue enviado correctamente.")

    def test_post_invalido_no_envia_correo(self):
        response = self.client.post(
            self.url,
            data={
                "nombre": "Ana Pérez",
                "correo": "correo-invalido",
                "asunto": "",
                "mensaje": "Mensaje de prueba.",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 0)
        self.assertContains(response, "Por favor corrige los errores del formulario.")
