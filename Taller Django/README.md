# Taller Django

## Ejecución rápida

1. Crear y activar entorno virtual.
2. Instalar dependencias:
   - `pip install django`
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

## Flujo funcional implementado

- Autenticación: registro, login, logout (POST), cambio de contraseña.
- Catálogo: categorías, productos por categoría, listado general.
- Carrito: actualización de cantidades por AJAX con CSRF y mensajes inline.
- Contacto: formulario y envío de correo con plantilla.
- Admin: acción para completar imágenes de productos desde API externa (si `IMAGE_API_KEY` está configurada).
