from django.conf import settings
from django.db import models


class Categoria(models.Model):
    """Modelo de categoría de productos."""

    descripCategoria = models.CharField(
        max_length=15,
        unique=True,
        verbose_name="Categoría",
    )

    class Meta:
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías de productos"

    def __str__(self):
        return self.descripCategoria


class Producto(models.Model):
    """Modelo de producto"""

    nombre = models.CharField(max_length=50, verbose_name="Nombre")
    descripcion = models.CharField(max_length=300, verbose_name="Descripción")
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.CASCADE,
        related_name="productos",
        verbose_name="Categoría",
    )
    precioUnitario = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name="Precio unitario",
    )
    unidad = models.CharField(max_length=20, verbose_name="Unidad")
    existencia = models.IntegerField(default=0, verbose_name="Existencia")
    imgGrande = models.ImageField(
        upload_to="productos",
        blank=True,
        null=True,
        verbose_name="Imagen grande",
    )
    imgPeque = models.ImageField(
        upload_to="iconos",
        blank=True,
        null=True,
        verbose_name="Imagen pequeña",
    )

    class Meta:
        verbose_name = "Producto"
        verbose_name_plural = "Productos"

    def __str__(self):
        return f"{self.nombre} — ${self.precioUnitario}"


class Carro(models.Model):
    """Modelo del carrito de compras basado en el diagrama de la BD."""

    ESTADO_ACTIVO = "activo"
    ESTADO_COMPRADO = "comprado"
    ESTADO_ANULADO = "anulado"

    ESTADO_CHOICES = [
        (ESTADO_ACTIVO, "Activo"),
        (ESTADO_COMPRADO, "Comprado"),
        (ESTADO_ANULADO, "Anulado"),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="items_carro",
        verbose_name="Usuario",
    )
    producto = models.ForeignKey(
        Producto,
        on_delete=models.CASCADE,
        related_name="en_carros",
        verbose_name="Producto",
    )
    cantidad = models.PositiveIntegerField(default=1, verbose_name="Cantidad")
    precioUnitario = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name="Precio unitario",
    )
    estado = models.CharField(
        max_length=10,
        choices=ESTADO_CHOICES,
        default=ESTADO_ACTIVO,
        verbose_name="Estado",
    )
    fechaCompra = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha de compra",
    )

    class Meta:
        verbose_name = "Ítem del carro"
        verbose_name_plural = "Ítems del carro"

    def __str__(self):
        return f"{self.usuario} — {self.producto.nombre} x{self.cantidad}"

    @property
    def subtotal(self):
        """Calcula el subtotal (precio × cantidad)."""
        return self.precioUnitario * self.cantidad

    @property
    def valUnit(self):
        """Alias semántico para el valor unitario al momento de agregar."""
        return self.precioUnitario
