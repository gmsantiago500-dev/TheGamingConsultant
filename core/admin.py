# Register your models here.
from django.contrib import admin
from .models import Organizacion, Categoria, Producto
from .models import Cliente, Venta, LineaVenta, Recomendacion

admin.site.register(Organizacion)
admin.site.register(Categoria)
admin.site.register(Producto)
admin.site.register(Cliente)
admin.site.register(Venta)
admin.site.register(LineaVenta)
admin.site.register(Recomendacion)