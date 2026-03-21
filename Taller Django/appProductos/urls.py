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
    path("carrito/", views.carrito, name="carrito"),
    path(
        "carrito/actualizar-cantidad/",
        views.actualizar_cantidad_carrito,
        name="actualizar_cantidad_carrito",
    ),
]
