from django.urls import path
from . import views

urlpatterns = [
    path('', views.catalogo_productos, name='catalogo'),
    path('nueva-venta/', views.nueva_venta, name='nueva_venta'),
        path('ventas/', views.lista_ventas, name='lista_ventas'),
    path('ventas/anular/<int:venta_id>/', views.anular_venta, name='anular_venta'),
]