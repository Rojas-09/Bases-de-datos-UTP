from django.contrib import admin
from .models import Categoria, Producto, Carro


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("id", "descripCategoria")
    search_fields = ("descripCategoria",)


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "categoria", "precioUnitario", "existencia", "unidad")
    list_filter = ("categoria",)
    search_fields = ("nombre", "descripcion")


@admin.register(Carro)
class CarroAdmin(admin.ModelAdmin):
    list_display = ("id", "usuario", "producto", "cantidad", "precioUnitario", "estado", "fechaCompra")
    list_filter = ("estado", "fechaCompra")
    search_fields = ("usuario__emailUsuario", "producto__nombre")
