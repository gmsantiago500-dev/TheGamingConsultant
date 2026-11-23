# Register your models here.
from django.contrib import admin
from .models import Organizacion, Categoria, Producto

admin.site.register(Organizacion)
admin.site.register(Categoria)
admin.site.register(Producto)