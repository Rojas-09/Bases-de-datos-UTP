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

    inputsCantidad.forEach((input) => {
        input.addEventListener('change', async (event) => {
            const itemId = event.target.dataset.itemId;
            const cantidad = event.target.value;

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
                    alert(data.error || 'No fue posible actualizar la cantidad.');
                    return;
                }

                const subtotalElemento = document.getElementById(`subtotal-item-${data.item_id}`);
                const totalElemento = document.getElementById('total-carrito');

                if (subtotalElemento) {
                    subtotalElemento.textContent = `$${data.subtotal}`;
                }
                if (totalElemento) {
                    totalElemento.textContent = `$${data.total_carrito}`;
                }
            } catch (error) {
                alert('Error de conexión al actualizar el carrito.');
            }
        });
    });
});
