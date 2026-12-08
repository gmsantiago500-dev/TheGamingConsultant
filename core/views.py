from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Sum, Count
from .models import Producto, Venta, LineaVenta, Recomendacion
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
        venta.save()
        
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