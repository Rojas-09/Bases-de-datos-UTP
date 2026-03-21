import json
from decimal import Decimal

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404
from django.views.decorators.http import require_POST

from .models import Carro, Categoria, Producto


def categorias(request):
    """Lista todas las categorías."""
    listaCateg = Categoria.objects.all()
    context = {
        "categorias": listaCateg,
        "titulo": "Categorías de Productos del Supermercado",
    }
    return render(request, "appProductos/categorias.html", context)


def productos_por_categoria(request, categoria_id):
    """Lista productos filtrados por categoría."""
    categoria = get_object_or_404(Categoria, pk=categoria_id)
    productos = Producto.objects.filter(categoria=categoria)
    context = {
        "categoria": categoria,
        "productos": productos,
        "titulo": f"Productos de {categoria.descripCategoria}",
    }
    return render(request, "appProductos/productos_por_categoria.html", context)


def todos_los_productos(request):
    """Lista todos los productos."""
    productos = Producto.objects.all()
    context = {
        "productos": productos,
        "titulo": "Todos los Productos",
    }
    return render(request, "appProductos/productos.html", context)


@login_required
def carrito(request):
    """Muestra el carrito del usuario autenticado."""
    items = Carro.objects.filter(usuario=request.user, estado="pendiente")
    total = sum(item.subtotal for item in items)
    context = {
        "items": items,
        "total": total,
        "titulo": "Mi Carrito de Compras",
    }
    return render(request, "appProductos/carrito.html", context)


@login_required
@require_POST
def actualizar_cantidad_carrito(request):
    """Actualiza por AJAX la cantidad de un ítem pendiente del carrito."""
    if request.headers.get("X-Requested-With") != "XMLHttpRequest":
        return JsonResponse({"error": "Solicitud inválida."}, status=400)

    try:
        data = json.loads(request.body)
    except (TypeError, json.JSONDecodeError):
        return JsonResponse({"error": "JSON inválido."}, status=400)

    item_id = data.get("item_id")
    cantidad = data.get("cantidad")

    try:
        cantidad = int(cantidad)
    except (TypeError, ValueError):
        return JsonResponse({"error": "La cantidad debe ser un entero."}, status=400)

    if cantidad < 1:
        return JsonResponse({"error": "La cantidad debe ser mayor o igual a 1."}, status=400)

    item = get_object_or_404(
        Carro,
        id=item_id,
        usuario=request.user,
        estado="pendiente",
    )
    item.cantidad = cantidad
    item.save(update_fields=["cantidad"])

    items_usuario = Carro.objects.filter(usuario=request.user, estado="pendiente")
    total_carrito = sum((carrito_item.subtotal for carrito_item in items_usuario), Decimal("0.00"))

    return JsonResponse(
        {
            "item_id": item.id,
            "cantidad": item.cantidad,
            "subtotal": str(item.subtotal),
            "total_carrito": str(total_carrito),
        }
    )
