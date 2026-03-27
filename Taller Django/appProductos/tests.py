import json
from decimal import Decimal
from unittest.mock import MagicMock, patch

from django.test import TestCase
from django.test.utils import override_settings
from django.urls import reverse
from django.core import mail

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
            estado=Carro.ESTADO_ACTIVO,
        )
        self.item_usuario_2 = Carro.objects.create(
            usuario=self.usuario_2,
            producto=self.producto,
            cantidad=1,
            precioUnitario=Decimal("2000.00"),
            estado=Carro.ESTADO_ACTIVO,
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
        self.assertEqual(data["subtotal_carrito"], "8000.00")
        self.assertEqual(data["iva"], "1520.00")
        self.assertEqual(data["envio"], "5000.00")
        self.assertEqual(data["total_carrito"], "14520.00")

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

    def test_rechaza_cantidad_superior_a_existencia(self):
        self.producto.existencia = 2
        self.producto.save(update_fields=["existencia"])
        self.client.force_login(self.usuario_1)
        response = self.client.post(
            self.url,
            data=json.dumps({"item_id": self.item_usuario_1.id, "cantidad": 3}),
            content_type="application/json",
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("inventario", response.json().get("error", "").lower())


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


class FlujoCompraTests(TestCase):
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            emailUsuario="compra@correo.com",
            nombresUsuario="Cliente Compra",
            password="ClaveSegura123!",
        )
        self.categoria = Categoria.objects.create(descripCategoria="Lacteos")
        self.producto = Producto.objects.create(
            nombre="Leche",
            descripcion="Leche entera",
            categoria=self.categoria,
            precioUnitario=Decimal("4500.00"),
            unidad="litro",
            existencia=20,
        )

    def test_agregar_al_carrito_crea_item_activo(self):
        self.client.force_login(self.usuario)
        response = self.client.post(reverse("agregar_al_carrito", args=[self.producto.id]))

        self.assertRedirects(response, reverse("carrito"))
        item = Carro.objects.get(usuario=self.usuario, producto=self.producto)
        self.assertEqual(item.estado, Carro.ESTADO_ACTIVO)
        self.assertEqual(item.cantidad, 1)

    def test_agregar_al_carrito_incrementa_si_item_ya_existe(self):
        Carro.objects.create(
            usuario=self.usuario,
            producto=self.producto,
            cantidad=2,
            precioUnitario=self.producto.precioUnitario,
            estado=Carro.ESTADO_ACTIVO,
        )
        self.client.force_login(self.usuario)
        self.client.post(reverse("agregar_al_carrito", args=[self.producto.id]))

        item = Carro.objects.get(usuario=self.usuario, producto=self.producto, estado=Carro.ESTADO_ACTIVO)
        self.assertEqual(item.cantidad, 3)

    def test_agregar_al_carrito_restringe_por_existencia(self):
        Carro.objects.create(
            usuario=self.usuario,
            producto=self.producto,
            cantidad=20,
            precioUnitario=self.producto.precioUnitario,
            estado=Carro.ESTADO_ACTIVO,
        )
        self.client.force_login(self.usuario)
        self.client.post(reverse("agregar_al_carrito", args=[self.producto.id]), follow=True)
        item = Carro.objects.get(usuario=self.usuario, producto=self.producto, estado=Carro.ESTADO_ACTIVO)
        self.assertEqual(item.cantidad, 20)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_pagar_carrito_envia_factura_y_marca_items_comprados(self):
        Carro.objects.create(
            usuario=self.usuario,
            producto=self.producto,
            cantidad=2,
            precioUnitario=self.producto.precioUnitario,
            estado=Carro.ESTADO_ACTIVO,
        )
        self.client.force_login(self.usuario)

        response = self.client.post(reverse("pagar_carrito"))

        self.assertRedirects(response, reverse("categorias"))
        item = Carro.objects.get(usuario=self.usuario, producto=self.producto)
        self.assertEqual(item.estado, Carro.ESTADO_COMPRADO)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.existencia, 18)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, [self.usuario.emailUsuario])

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_pagar_carrito_falla_si_no_hay_existencia_suficiente(self):
        self.producto.existencia = 1
        self.producto.save(update_fields=["existencia"])
        Carro.objects.create(
            usuario=self.usuario,
            producto=self.producto,
            cantidad=2,
            precioUnitario=self.producto.precioUnitario,
            estado=Carro.ESTADO_ACTIVO,
        )
        self.client.force_login(self.usuario)
        response = self.client.post(reverse("pagar_carrito"))
        self.assertRedirects(response, reverse("carrito"))
        item = Carro.objects.get(usuario=self.usuario, producto=self.producto)
        self.assertEqual(item.estado, Carro.ESTADO_ACTIVO)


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

