from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404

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
