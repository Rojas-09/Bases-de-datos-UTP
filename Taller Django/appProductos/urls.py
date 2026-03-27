from django.urls import path
from . import views

urlpatterns = [
    path("categorias/", views.categorias, name="categorias"),
    path(
        "categorias/<int:categoria_id>/",
        views.productos_por_categoria,
        name="productos_por_categoria",
    ),
    path("productos/", views.todos_los_productos, name="productos"),
    path("productos/<int:producto_id>/", views.detalle_producto, name="detalle_producto"),
    path(
        "productos/<int:producto_id>/agregar/",
        views.agregar_al_carrito,
        name="agregar_al_carrito",
    ),
    path("carrito/", views.carrito, name="carrito"),
    path(
        "carrito/actualizar-cantidad/",
        views.actualizar_cantidad_carrito,
        name="actualizar_cantidad_carrito",
    ),
    path("carrito/pagar/", views.pagar_carrito, name="pagar_carrito"),
]
