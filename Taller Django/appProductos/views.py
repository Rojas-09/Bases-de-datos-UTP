import json
import logging

from django.db import transaction
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from django.core.mail import EmailMessage
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.template.loader import render_to_string
from django.views.decorators.http import require_POST

from .models import Carro, Categoria, Producto
from .helpers import consultar_carro

logger = logging.getLogger(__name__)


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
    q = request.GET.get("q", "").strip()
    ordenar = request.GET.get("ordenar", "nombre")
    productos = Producto.objects.filter(categoria=categoria)
    if q:
        productos = productos.filter(nombre__icontains=q)
    if ordenar == "precio":
        productos = productos.order_by("precioUnitario", "nombre")
    elif ordenar == "existencia":
        productos = productos.order_by("-existencia", "nombre")
    else:
        productos = productos.order_by("nombre")
    paginator = Paginator(productos, 9)
    page_obj = paginator.get_page(request.GET.get("page"))
    context = {
        "categoria": categoria,
        "productos": page_obj.object_list,
        "page_obj": page_obj,
        "titulo": f"Productos de {categoria.descripCategoria}",
        "q": q,
        "ordenar": ordenar,
    }
    return render(request, "appProductos/productos_por_categoria.html", context)


def todos_los_productos(request):
    """Lista todos los productos."""
    q = request.GET.get("q", "").strip()
    ordenar = request.GET.get("ordenar", "nombre")
    productos = Producto.objects.select_related("categoria")
    if q:
        productos = productos.filter(nombre__icontains=q)
    if ordenar == "precio":
        productos = productos.order_by("precioUnitario", "nombre")
    elif ordenar == "existencia":
        productos = productos.order_by("-existencia", "nombre")
    else:
        productos = productos.order_by("nombre")
    paginator = Paginator(productos, 9)
    page_obj = paginator.get_page(request.GET.get("page"))
    context = {
        "productos": page_obj.object_list,
        "page_obj": page_obj,
        "titulo": "Todos los Productos",
        "q": q,
        "ordenar": ordenar,
    }
    return render(request, "appProductos/productos.html", context)


def detalle_producto(request, producto_id):
    producto = get_object_or_404(Producto, pk=producto_id)
    context = {
        "producto": producto,
        "titulo": f"Detalle de {producto.nombre}",
    }
    return render(request, "appProductos/detalle_producto.html", context)


@login_required
@require_POST
def agregar_al_carrito(request, producto_id):
    producto = get_object_or_404(Producto, pk=producto_id)
    if producto.existencia < 1:
        messages.error(request, "Este producto no tiene inventario disponible.")
        return redirect("detalle_producto", producto_id=producto.id)

    item, creado = Carro.objects.get_or_create(
        usuario=request.user,
        producto=producto,
        estado=Carro.ESTADO_ACTIVO,
        defaults={"cantidad": 1, "precioUnitario": producto.precioUnitario},
    )
    if not creado:
        if item.cantidad + 1 > producto.existencia:
            messages.error(request, "No puedes agregar más unidades que las disponibles.")
            return redirect("carrito")
        item.cantidad += 1
        item.save(update_fields=["cantidad"])

    messages.success(request, f"{producto.nombre} fue agregado al carrito.")
    return redirect("carrito")


@login_required
def carrito(request):
    """Muestra el carrito del usuario autenticado."""
    context = consultar_carro(request.user)
    context["titulo"] = "Mi Carrito de Compras"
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
        estado=Carro.ESTADO_ACTIVO,
    )
    if cantidad > item.producto.existencia:
        return JsonResponse(
            {"error": "La cantidad supera el inventario disponible."},
            status=400,
        )
    item.cantidad = cantidad
    item.save(update_fields=["cantidad"])

    contexto = consultar_carro(request.user)

    return JsonResponse(
        {
            "item_id": item.id,
            "cantidad": item.cantidad,
            "subtotal": str(item.subtotal),
            "subtotal_carrito": str(contexto["subtotal"]),
            "iva": str(contexto["iva"]),
            "envio": str(contexto["envio"]),
            "total_carrito": str(contexto["total"]),
        }
    )


@login_required
@require_POST
def pagar_carrito(request):
    with transaction.atomic():
        items = (
            Carro.objects.select_for_update()
            .select_related("producto")
            .filter(usuario=request.user, estado=Carro.ESTADO_ACTIVO)
            .order_by("id")
        )
        if not items.exists():
            messages.warning(request, "Tu carrito está vacío.")
            return redirect("carrito")

        for item in items:
            if item.cantidad > item.producto.existencia:
                messages.error(
                    request,
                    f"No hay inventario suficiente para {item.producto.nombre}.",
                )
                return redirect("carrito")

        contexto = consultar_carro(request.user)
        contexto_email = {
            "usuario": request.user,
            **contexto,
        }
        html_body = render_to_string("appProductos/html_email.html", contexto_email)
        email = EmailMessage(
            subject="Factura de compra - SuperMarket",
            body=html_body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[request.user.emailUsuario],
        )
        email.content_subtype = "html"
        try:
            email.send()
        except Exception:
            logger.exception(
                "Fallo al enviar factura de compra",
                extra={"usuario": request.user.emailUsuario},
            )
            messages.error(
                request,
                "No fue posible enviar la factura por correo. Intenta nuevamente.",
            )
            return redirect("carrito")

        for item in items:
            producto = item.producto
            producto.existencia -= item.cantidad
            producto.save(update_fields=["existencia"])

        items.update(estado=Carro.ESTADO_COMPRADO)

    messages.success(request, "Pago realizado. Revisa tu correo para ver la factura.")
    return redirect("categorias")
