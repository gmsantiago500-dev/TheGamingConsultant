from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Sum, Count
from .models import Producto, Venta, LineaVenta, Cliente, Recomendacion, OrdenCompra, Proveedor, LogActividad
from .forms import VentaForm, LineaVentaForm, AsesorForm


def catalogo_productos(request):
    # Obtenemos todos los productos de la base de datos
    lista_productos = Producto.objects.all()
    # Se los pasamos al HTML
    return render(request, 'core/catalogo.html', {'productos': lista_productos})


@login_required
@staff_member_required
def nueva_venta(request):
    if request.method == 'POST':
        venta_form = VentaForm(request.POST)
        linea_form = LineaVentaForm(request.POST)
        
        if venta_form.is_valid() and linea_form.is_valid():
            # Guardamos la venta pero no la confirmamos aún en la BD
            venta = venta_form.save(commit=False)
            
            # Obtenemos el producto y la cantidad del formulario
            producto = linea_form.cleaned_data['producto']
            cantidad = linea_form.cleaned_data['cantidad']
            
            # Verificamos el stock (HU-08)
            if producto.stock >= cantidad:
                # Calculamos el total
                subtotal = producto.precio * cantidad
                venta.total = subtotal
                venta.save() # Ahora sí se guarda la venta
                
                # Creamos la línea de venta
                linea = linea_form.save(commit=False)
                linea.venta = venta
                linea.subtotal = subtotal
                linea.save()
                
                # Descontamos el stock
                producto.stock -= cantidad
                producto.save()

                # Registramos la acción en el log de actividad
                LogActividad.objects.create(usuario=request.user, accion=f"Registró la venta #{venta.id} por un total de ${venta.total}")
                
                return redirect('catalogo') # Redirige al catálogo tras la venta
            else:
                linea_form.add_error('cantidad', 'No hay suficiente stock disponible.')
    else:
        venta_form = VentaForm()
        linea_form = LineaVentaForm()

    return render(request, 'core/nueva_venta.html', {
        'venta_form': venta_form,
        'linea_form': linea_form
    })

@login_required
@staff_member_required
def lista_ventas(request):
    ventas = Venta.objects.all().order_by('-fecha') # Ordenadas de más reciente a más antigua
    return render(request, 'core/lista_ventas.html', {'ventas': ventas})

@login_required
@staff_member_required
def anular_venta(request, venta_id):
    venta = Venta.objects.get(id=venta_id)
    
    if not venta.anulada:
        # Devolver el stock de cada línea de venta
        for linea in venta.lineas.all():
            producto = linea.producto
            producto.stock += linea.cantidad
            producto.save()
            
        # Marcar la venta como anulada
        venta.anulada = True
        venta.motivo_anulacion = "Anulación desde panel; motivo pendiente de formulario en TFG"
        venta.save()

        # Registrar la acción en el log de actividad
        LogActividad.objects.create(usuario=request.user, accion=f"Anuló la venta #{venta.id} y repuso el stock")
        
    return redirect('lista_ventas')

@login_required
def asesor_experto(request):
    recomendaciones = None
    if request.method == 'POST':
        form = AsesorForm(request.POST)
        if form.is_valid():
            tipo_juego = form.cleaned_data['tipo_juego']
            presupuesto = form.cleaned_data['presupuesto']
            formato = form.cleaned_data['formato']

            # 1. Filtramos por presupuesto, formato y stock
            productos = Producto.objects.filter(
                precio__lte=presupuesto, 
                formato=formato,
                stock__gt=0
            )
            
            # 2. Aplicamos las REGLAS (El motor del Asesor)
            if tipo_juego == 'shooter':
                # Para shooters priorizamos procesadores de alto rendimiento en single-core
                # Buscamos i5/i7/i9, Ryzen 5/7/9, o Core Ultra 5/7/9
                productos = productos.filter(cpu__iregex=r'(i5|i7|i9|Ryzen 5|Ryzen 7|Ryzen 9|Ultra 5|Ultra 7|Ultra 9)')
            elif tipo_juego == 'rpg':
                # Para RPG AAA priorizamos tarjetas gráficas de gama alta
                # Buscamos RTX 4070/4080/4090/5070/5080/5090, o RX 7800/7900/9070
                productos = productos.filter(gpu__iregex=r'(4070|4080|4090|5070|5080|5090|7800|7900|9070)')
            elif tipo_juego == 'estrategia':
                # Para estrategia/simulación, una buena cantidad de RAM y CPU son clave
                productos = productos.filter(ram__iregex=r'(32GB|64GB)')
            
            # Ordenamos por precio de mayor a menor y sacamos los 3 mejores
            recomendaciones = productos.order_by('-precio')[:3]

            # 3. Guardamos el registro (HU-12)
            Recomendacion.objects.create(
                perfil_juego=tipo_juego,
                presupuesto=presupuesto,
                productos_sugeridos=", ".join([p.nombre for p in recomendaciones])
            )
    else:
        form = AsesorForm()

    return render(request, 'core/asesor.html', {'form': form, 'recomendaciones': recomendaciones})

def detalle_producto(request, producto_id):
    producto = Producto.objects.get(id=producto_id)
    return render(request, 'core/detalle_producto.html', {'producto': producto})

@login_required
@staff_member_required
def reporte_ventas(request):
    # Obtenemos todas las ventas no anuladas
    ventas = Venta.objects.filter(anulada=False).order_by('-fecha')
    # Calculamos el total facturado
    total_facturado = ventas.aggregate(Sum('total'))['total__sum'] or 0
    
    return render(request, 'core/reporte_ventas.html', {
        'ventas': ventas,
        'total_facturado': total_facturado
    })

@login_required
@staff_member_required
def reporte_stock_bajo(request):
    # Definimos un umbral de stock bajo (ej. menos de 5 unidades)
    UMBRAL_STOCK = 5
    productos_bajos = Producto.objects.filter(stock__lte=UMBRAL_STOCK).order_by('stock')
    
    return render(request, 'core/reporte_stock_bajo.html', {
        'productos': productos_bajos,
        'umbral': UMBRAL_STOCK
    })

@login_required
@staff_member_required
def dashboard_estadisticas(request):
    # 1. Ventas totales y facturación
    ventas_validas = Venta.objects.filter(anulada=False)
    total_ventas = ventas_validas.count()
    ingresos_totales = ventas_validas.aggregate(Sum('total'))['total__sum'] or 0

    # 2. Perfiles más consultados en el Asesor
    perfiles_asesor = Recomendacion.objects.values('perfil_juego').annotate(cantidad=Count('id')).order_by('-cantidad')

    return render(request, 'core/dashboard.html', {
        'total_ventas': total_ventas,
        'ingresos_totales': ingresos_totales,
        'perfiles_asesor': perfiles_asesor
    })

# --- VISTAS DEL CARRITO ---
@login_required
def agregar_al_carrito(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    carrito = request.session.get('carrito', {})
    
    # Si el producto ya está en el carrito, sumamos 1
    if str(producto.id) in carrito:
        carrito[str(producto.id)] += 1
    else:
        carrito[str(producto.id)] = 1
        
    request.session['carrito'] = carrito
    return redirect('ver_carrito')

@login_required
def ver_carrito(request):
    carrito = request.session.get('carrito', {})
    items_carrito = []
    total = 0
    
    for prod_id, cantidad in carrito.items():
        producto = Producto.objects.get(id=prod_id)
        subtotal = producto.precio * cantidad
        total += subtotal
        items_carrito.append({
            'producto': producto,
            'cantidad': cantidad,
            'subtotal': subtotal
        })
        
    return render(request, 'core/carrito.html', {'items': items_carrito, 'total': total})

@login_required
def eliminar_del_carrito(request, producto_id):
    carrito = request.session.get('carrito', {})
    if str(producto_id) in carrito:
        del carrito[str(producto_id)]
    request.session['carrito'] = carrito
    return redirect('ver_carrito')

@login_required
def checkout(request):
    carrito = request.session.get('carrito', {})
    if not carrito:
        return redirect('catalogo') # Si está vacío, volvemos al catálogo

    # Creamos o recuperamos un "Cliente" vinculado al usuario de la sesión
    cliente, created = Cliente.objects.get_or_create(
        nombre=request.user.username,
        defaults={'dni': '00000000T', 'email': 'cliente@test.com', 'telefono': '600000000'}
    )

    # Creamos la Venta
    nueva_venta = Venta.objects.create(cliente=cliente, total=0)
    total_venta = 0

    # Procesamos cada producto
    for prod_id, cantidad in carrito.items():
        producto = Producto.objects.get(id=prod_id)
        
        # Comprobamos stock
        if producto.stock >= cantidad:
            subtotal = producto.precio * cantidad
            
            # Creamos la línea de venta
            LineaVenta.objects.create(
                venta=nueva_venta,
                producto=producto,
                cantidad=cantidad,
                subtotal=subtotal
            )
            
            # Actualizamos stock
            producto.stock -= cantidad
            producto.save()
            
            total_venta += subtotal
        else:
            # Si no hay stock, lo ideal sería manejar el error, pero para el MVP lo ignoramos o ajustamos
            pass 

    # Actualizamos el total de la venta y vaciamos el carrito
    nueva_venta.total = total_venta
    nueva_venta.save()
    request.session['carrito'] = {}

    # Registramos la acción en el log de actividad
    LogActividad.objects.create(usuario=request.user, accion=f"Realizó una compra online. Pedido #{nueva_venta.id} por ${nueva_venta.total}")

    return render(request, 'core/checkout_exitoso.html', {'venta': nueva_venta})

# --- VISTAS DE COMPRAS Y PROVEEDORES (TFG) ---
@login_required
@staff_member_required
def lista_ordenes_compra(request):
    # Traemos todas las órdenes, primero las no recibidas, luego por fecha
    ordenes = OrdenCompra.objects.all().order_by('recibida', '-fecha')
    return render(request, 'core/lista_ordenes.html', {'ordenes': ordenes})

@login_required
@staff_member_required
def recibir_orden_compra(request, orden_id):
    orden = OrdenCompra.objects.get(id=orden_id)
    
    if not orden.recibida:
        # 1. Sumar el stock al producto
        producto = orden.producto
        producto.stock += orden.cantidad
        producto.save()
        
        # 2. Marcar la orden como recibida
        orden.recibida = True
        orden.save()

        # 3. Registrar la acción en el log de actividad
        LogActividad.objects.create(usuario=request.user, accion=f"Recibió la mercancía de la orden #{orden.id} (Producto: {producto.nombre})")
        
    return redirect('lista_ordenes_compra')

# Mini api para obtener el precio de un producto (para el carrito dinámico)
def api_precio_producto(request, producto_id):
    try:
        producto = Producto.objects.get(id=producto_id)
        return JsonResponse({'precio': float(producto.precio)})
    except Producto.DoesNotExist:
        return JsonResponse({'precio': 0})

@login_required
def mis_pedidos(request):
    try:
        # Buscamos el cliente que se creó automáticamente con el nombre del usuario
        cliente = Cliente.objects.get(nombre=request.user.username)
        # Traemos todas sus ventas, de la más reciente a la más antigua
        pedidos = Venta.objects.filter(cliente=cliente).order_by('-fecha')
    except Cliente.DoesNotExist:
        # Si el usuario no ha comprado nunca, no existirá el cliente
        pedidos = []
        
    return render(request, 'core/mis_pedidos.html', {'pedidos': pedidos})