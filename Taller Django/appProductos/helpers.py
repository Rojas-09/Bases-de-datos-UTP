from decimal import Decimal

from .models import Carro

IVA_RATE = Decimal("0.19")
ENVIO_FIJO = Decimal("5000.00")


def consultar_carro(usuario):
    items = (
        Carro.objects.filter(usuario=usuario, estado=Carro.ESTADO_ACTIVO)
        .select_related("producto")
        .order_by("id")
    )
    subtotal = sum((item.subtotal for item in items), Decimal("0.00"))
    iva = (subtotal * IVA_RATE).quantize(Decimal("0.01"))
    envio = ENVIO_FIJO if items.exists() else Decimal("0.00")
    total = (subtotal + iva + envio).quantize(Decimal("0.01"))
    return {
        "items": items,
        "subtotal": subtotal.quantize(Decimal("0.01")),
        "iva": iva,
        "envio": envio,
        "total": total,
    }
