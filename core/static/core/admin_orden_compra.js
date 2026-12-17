document.addEventListener('DOMContentLoaded', function() {
    const productoSelect = document.getElementById('id_producto');
    const cantidadInput = document.getElementById('id_cantidad');
    const totalDiv = document.querySelector('.field-total .readonly');

    if (productoSelect && cantidadInput && totalDiv) {
        function actualizarTotal() {
            const productoId = productoSelect.value;
            const cantidad = parseInt(cantidadInput.value) || 0;
            
            if (productoId) {
                fetch(`/api/producto/${productoId}/precio/`)
                    .then(response => response.json())
                    .then(data => {
                        const precio = data.precio;
                        const total = precio * 0.70 * cantidad;
                        totalDiv.textContent = total.toFixed(2); // Muestra 2 decimales
                    });
            } else {
                totalDiv.textContent = '0.00';
            }
        }

        productoSelect.addEventListener('change', actualizarTotal);
        cantidadInput.addEventListener('input', actualizarTotal);
        
        // Si ya hay un producto seleccionado al cargar (editando), actualizamos
        actualizarTotal();
    }
});