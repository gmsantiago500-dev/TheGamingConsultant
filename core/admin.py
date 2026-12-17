# Register your models here.
from django.contrib import admin
from .models import Organizacion, Categoria, Producto, Cliente, Venta, LineaVenta, Recomendacion, Proveedor, OrdenCompra

admin.site.register(Organizacion)
admin.site.register(Categoria)
admin.site.register(Producto)
admin.site.register(Cliente)
admin.site.register(Venta)
admin.site.register(LineaVenta)
admin.site.register(Recomendacion)
admin.site.register(Proveedor)

@admin.register(OrdenCompra)
class OrdenCompraAdmin(admin.ModelAdmin):
    list_display = ('id', 'proveedor', 'producto', 'cantidad', 'total', 'recibida')
    readonly_fields = ('total',)
    class Media:
        js = ('core/admin_orden_compra.js',) 
from .models import Organizacion, Categoria, Producto, Cliente, Venta, LineaVenta, Recomendacion, Proveedor, OrdenCompra, LogActividad

@admin.register(LogActividad)
class LogActividadAdmin(admin.ModelAdmin):
    list_display = ('fecha', 'usuario', 'accion')
    readonly_fields = ('usuario', 'accion', 'fecha')
    
    # Esto evita que se puedan añadir o borrar logs a mano desde el admin
    def has_add_permission(self, request): return False
    def has_delete_permission(self, request, obj=None): return False