// ========================================
// JavaScript principal del proyecto
// ========================================

document.addEventListener('DOMContentLoaded', () => {
    console.log('WorkShopDjango cargado correctamente.');

    const tablaCarrito = document.getElementById('tabla-carrito');
    if (!tablaCarrito) {
        return;
    }

    const urlActualizar = tablaCarrito.dataset.urlActualizar;
    const mensajesCarrito = document.getElementById('carrito-mensajes');

    const getCookie = (name) => {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i += 1) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === `${name}=`) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    };

    const csrfToken = getCookie('csrftoken');
    const inputsCantidad = tablaCarrito.querySelectorAll('.input-cantidad-carrito');

    const mostrarMensaje = (tipo, mensaje) => {
        if (!mensajesCarrito) {
            return;
        }

        mensajesCarrito.innerHTML = `
            <div class="alert alert-${tipo} mb-0" role="alert">
                ${mensaje}
            </div>
        `;
    };

    inputsCantidad.forEach((input) => {
        input.addEventListener('change', async (event) => {
            const inputCantidad = event.target;
            const itemId = inputCantidad.dataset.itemId;
            const cantidad = inputCantidad.value;

            inputCantidad.disabled = true;

            try {
                const respuesta = await fetch(urlActualizar, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': csrfToken,
                        'X-Requested-With': 'XMLHttpRequest',
                    },
                    body: JSON.stringify({
                        item_id: itemId,
                        cantidad,
                    }),
                });

                const data = await respuesta.json();

                if (!respuesta.ok) {
                    mostrarMensaje('danger', data.error || 'No fue posible actualizar la cantidad.');
                    return;
                }

                const subtotalElemento = document.getElementById(`subtotal-item-${data.item_id}`);
                const subtotalCarritoElemento = document.getElementById('subtotal-carrito');
                const ivaElemento = document.getElementById('iva-carrito');
                const envioElemento = document.getElementById('envio-carrito');
                const totalElemento = document.getElementById('total-carrito');

                if (subtotalElemento) {
                    subtotalElemento.textContent = `$${data.subtotal}`;
                }
                if (subtotalCarritoElemento) {
                    subtotalCarritoElemento.textContent = `$${data.subtotal_carrito}`;
                }
                if (ivaElemento) {
                    ivaElemento.textContent = `$${data.iva}`;
                }
                if (envioElemento) {
                    envioElemento.textContent = `$${data.envio}`;
                }
                if (totalElemento) {
                    totalElemento.textContent = `$${data.total_carrito}`;
                }
                mostrarMensaje('success', 'Cantidad actualizada correctamente.');
            } catch (error) {
                mostrarMensaje('danger', 'Error de conexión al actualizar el carrito.');
            } finally {
                inputCantidad.disabled = false;
            }
        });
    });
});
