import json
from decimal import Decimal
from unittest.mock import MagicMock, patch

from django.test import TestCase
from django.test.utils import override_settings
from django.urls import reverse

from .models import Carro, Categoria, Producto
from .services import buscar_urls_imagenes_producto
from appUsuarios.models import Usuario


class CarroModelTests(TestCase):
    def test_subtotal_calcula_precio_por_cantidad(self):
        usuario = Usuario.objects.create_user(
            emailUsuario="carro@correo.com",
            nombresUsuario="Usuario Carro",
            password="ClaveSegura123!",
        )
        categoria = Categoria.objects.create(descripCategoria="Aseo")
        producto = Producto.objects.create(
            nombre="Jabon",
            descripcion="Jabon de prueba",
            categoria=categoria,
            precioUnitario=Decimal("5000.00"),
            unidad="unidad",
            existencia=20,
        )
        item = Carro.objects.create(
            usuario=usuario,
            producto=producto,
            cantidad=3,
            precioUnitario=Decimal("5000.00"),
        )

        self.assertEqual(item.subtotal, Decimal("15000.00"))


class ActualizarCantidadCarritoTests(TestCase):
    def setUp(self):
        self.usuario_1 = Usuario.objects.create_user(
            emailUsuario="cliente1@correo.com",
            nombresUsuario="Cliente Uno",
            password="ClaveSegura123!",
        )
        self.usuario_2 = Usuario.objects.create_user(
            emailUsuario="cliente2@correo.com",
            nombresUsuario="Cliente Dos",
            password="ClaveSegura123!",
        )
        self.categoria = Categoria.objects.create(descripCategoria="Frutas")
        self.producto = Producto.objects.create(
            nombre="Manzana",
            descripcion="Manzana roja",
            categoria=self.categoria,
            precioUnitario=Decimal("2000.00"),
            unidad="unidad",
            existencia=100,
        )
        self.item_usuario_1 = Carro.objects.create(
            usuario=self.usuario_1,
            producto=self.producto,
            cantidad=2,
            precioUnitario=Decimal("2000.00"),
            estado="pendiente",
        )
        self.item_usuario_2 = Carro.objects.create(
            usuario=self.usuario_2,
            producto=self.producto,
            cantidad=1,
            precioUnitario=Decimal("2000.00"),
            estado="pendiente",
        )
        self.url = reverse("actualizar_cantidad_carrito")

    def test_actualizacion_ajax_exitosa(self):
        self.client.force_login(self.usuario_1)
        response = self.client.post(
            self.url,
            data=json.dumps({"item_id": self.item_usuario_1.id, "cantidad": 4}),
            content_type="application/json",
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.item_usuario_1.refresh_from_db()

        self.assertEqual(self.item_usuario_1.cantidad, 4)
        self.assertEqual(data["item_id"], self.item_usuario_1.id)
        self.assertEqual(data["cantidad"], 4)
        self.assertEqual(data["subtotal"], "8000.00")
        self.assertEqual(data["total_carrito"], "8000.00")

    def test_cantidad_invalida_retorna_400(self):
        self.client.force_login(self.usuario_1)
        response = self.client.post(
            self.url,
            data=json.dumps({"item_id": self.item_usuario_1.id, "cantidad": 0}),
            content_type="application/json",
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json())

    def test_no_permite_actualizar_item_de_otro_usuario(self):
        self.client.force_login(self.usuario_1)
        response = self.client.post(
            self.url,
            data=json.dumps({"item_id": self.item_usuario_2.id, "cantidad": 3}),
            content_type="application/json",
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )

        self.assertEqual(response.status_code, 404)

    def test_rechaza_request_sin_cabecera_ajax(self):
        self.client.force_login(self.usuario_1)
        response = self.client.post(
            self.url,
            data=json.dumps({"item_id": self.item_usuario_1.id, "cantidad": 3}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json())


class PaginasPublicasYCarritoTests(TestCase):
    def test_paginas_publicas_cargan_correctamente(self):
        for nombre_url in ("home", "categorias", "productos"):
            with self.subTest(url=nombre_url):
                response = self.client.get(reverse(nombre_url))
                self.assertEqual(response.status_code, 200)

    def test_carrito_redirige_a_login_si_usuario_anonimo(self):
        url_carrito = reverse("carrito")
        response = self.client.get(url_carrito)
        self.assertRedirects(response, f"{reverse('login')}?next={url_carrito}")


class ServiciosImagenesTests(TestCase):
    @override_settings(IMAGE_API_KEY="")
    def test_buscar_urls_imagenes_falla_sin_api_key(self):
        with self.assertRaises(RuntimeError) as ctx:
            buscar_urls_imagenes_producto("manzana frutas")
        self.assertIn("falta IMAGE_API_KEY", str(ctx.exception))

    @override_settings(IMAGE_API_KEY="clave-prueba", IMAGE_API_BASE_URL="https://api.pexels.com/v1")
    @patch("appProductos.services.urlopen")
    def test_buscar_urls_imagenes_retorna_medium_y_large(self, mock_urlopen):
        respuesta = MagicMock()
        respuesta.read.return_value = (
            b'{"photos":[{"src":{"medium":"https://img/med.jpg","large":"https://img/lg.jpg"}}]}'
        )
        mock_urlopen.return_value.__enter__.return_value = respuesta

        pequena, grande = buscar_urls_imagenes_producto("manzana frutas")

        self.assertEqual(pequena, "https://img/med.jpg")
        self.assertEqual(grande, "https://img/lg.jpg")

    @override_settings(IMAGE_API_KEY="clave-prueba")
    @patch("appProductos.services.urlopen")
    def test_buscar_urls_imagenes_falla_respuesta_malformada(self, mock_urlopen):
        respuesta = MagicMock()
        respuesta.read.return_value = b'{"photos":[{"src":{"medium":"https://img/med.jpg"}}]}'
        mock_urlopen.return_value.__enter__.return_value = respuesta

        with self.assertRaises(RuntimeError) as ctx:
            buscar_urls_imagenes_producto("manzana frutas")

        self.assertIn("formato esperado", str(ctx.exception))

