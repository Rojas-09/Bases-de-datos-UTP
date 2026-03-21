from decimal import Decimal

from django.test import TestCase

from .models import Carro, Categoria, Producto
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
