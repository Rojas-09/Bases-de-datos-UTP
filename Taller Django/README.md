# Taller Django

## Ejecución rápida

1. Crear y activar entorno virtual.
2. Instalar dependencias:
   - `pip install django django-widget-tweaks pillow`
3. Ejecutar migraciones:
   - `python manage.py migrate`
4. Iniciar servidor:
   - `python manage.py runserver`

## Variables de entorno

Usa `.env.example` como referencia para configurar:

- Seguridad base: `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`
- Cookies/CSRF producción: `CSRF_TRUSTED_ORIGINS`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, `CSRF_COOKIE_HTTPONLY`, `SESSION_COOKIE_SAMESITE`, `CSRF_COOKIE_SAMESITE`
- Correo: `EMAIL_*`, `DEFAULT_FROM_EMAIL`
- API imágenes (opcional): `IMAGE_API_KEY`, `IMAGE_API_BASE_URL`
- Base de datos: `DB_ENGINE` (`sqlite` o `postgres`), `DB_*` para PostgreSQL
- Seguridad HTTPS: `SECURE_SSL_REDIRECT`, `SECURE_HSTS_*`
- Observabilidad: `LOG_LEVEL`

## Flujo funcional implementado

- Autenticación: registro, login, logout (POST), cambio de contraseña.
- Catálogo: categorías, productos por categoría, listado general.
- Detalle de producto: vista con imagen grande y botón de agregar.
- Carrito: agregar/incrementar ítems, actualización de cantidades por AJAX con CSRF y mensajes inline.
- Totales de compra: subtotal, IVA (19%), envío fijo y total.
- Pago: envío de factura HTML por correo y cambio de estado del carrito a `comprado`.
- Control de inventario: validación de stock en agregar/editar carrito y checkout transaccional.
- Contacto: formulario y envío de correo con plantilla.
- Admin: acción para completar imágenes de productos desde API externa (si `IMAGE_API_KEY` está configurada).

## Calidad y entrega continua

- CI con GitHub Actions en `.github/workflows/django-ci.yml` (check + tests en push/PR).
- Logging configurable por entorno con `LOG_LEVEL`.
