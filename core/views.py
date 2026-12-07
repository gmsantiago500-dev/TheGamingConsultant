from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Producto, Venta, LineaVenta
from .forms import VentaForm, LineaVentaForm
from django.contrib.admin.views.decorators import staff_member_required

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