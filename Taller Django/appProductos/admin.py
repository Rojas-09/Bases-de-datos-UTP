import os
from urllib.parse import urlparse

from django.contrib import admin, messages
from django.utils.text import slugify

from .models import Carro, Categoria, Producto
from .services import buscar_urls_imagenes_producto, descargar_imagen_como_contentfile


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("id", "descripCategoria")
    search_fields = ("descripCategoria",)


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "categoria", "precioUnitario", "existencia", "unidad")
    list_filter = ("categoria",)
    search_fields = ("nombre", "descripcion")
    actions = ("completar_imagenes_desde_api",)

    def _completar_imagenes_si_faltan(self, producto):
        necesita_peque = not producto.imgPeque
        necesita_grande = not producto.imgGrande

        if not (necesita_peque or necesita_grande):
            return False

        consulta = f"{producto.nombre} {producto.categoria.descripCategoria}"
        slug_base = slugify(producto.nombre) or f"producto-{producto.pk or 'nuevo'}"
        url_peque, url_grande = buscar_urls_imagenes_producto(consulta)

        if necesita_peque:
            ext_peque = os.path.splitext(urlparse(url_peque).path)[1] or ".jpg"
            producto.imgPeque.save(
                f"{slug_base}-peque{ext_peque}",
                descargar_imagen_como_contentfile(url_peque),
                save=False,
            )

        if necesita_grande:
            ext_grande = os.path.splitext(urlparse(url_grande).path)[1] or ".jpg"
            producto.imgGrande.save(
                f"{slug_base}-grande{ext_grande}",
                descargar_imagen_como_contentfile(url_grande),
                save=False,
            )

        return True

    def save_model(self, request, obj, form, change):
        try:
            self._completar_imagenes_si_faltan(obj)
        except RuntimeError as exc:
            self.message_user(
                request,
                f"No se pudo autocompletar imagen para '{obj.nombre}': {exc}",
                level=messages.WARNING,
            )
        super().save_model(request, obj, form, change)

    @admin.action(description="Completar imágenes faltantes desde API")
    def completar_imagenes_desde_api(self, request, queryset):
        exitos = 0
        sin_cambios = 0
        errores = 0

        for producto in queryset:
            if not (not producto.imgPeque or not producto.imgGrande):
                sin_cambios += 1
                continue

            try:
                if self._completar_imagenes_si_faltan(producto):
                    producto.save()
                    exitos += 1
                else:
                    sin_cambios += 1
            except RuntimeError as exc:
                errores += 1
                self.message_user(
                    request,
                    f"No se pudieron completar imágenes para '{producto.nombre}': {exc}",
                    level=messages.ERROR,
                )

        if exitos:
            self.message_user(
                request,
                f"Se actualizaron imágenes en {exitos} producto(s).",
                level=messages.SUCCESS,
            )
        if sin_cambios:
            self.message_user(
                request,
                f"{sin_cambios} producto(s) ya tenían ambas imágenes.",
                level=messages.WARNING,
            )
        if errores:
            self.message_user(
                request,
                f"Hubo errores en {errores} producto(s) durante la integración con API.",
                level=messages.ERROR,
            )


@admin.register(Carro)
class CarroAdmin(admin.ModelAdmin):
    list_display = ("id", "usuario", "producto", "cantidad", "precioUnitario", "estado", "fechaCompra")
    list_filter = ("estado", "fechaCompra")
    search_fields = ("usuario__emailUsuario", "producto__nombre")
