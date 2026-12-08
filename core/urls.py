from django.urls import path
from . import views

urlpatterns = [
    path('', views.catalogo_productos, name='catalogo'),
    path('nueva-venta/', views.nueva_venta, name='nueva_venta'),
    path('ventas/', views.lista_ventas, name='lista_ventas'),
    path('ventas/anular/<int:venta_id>/', views.anular_venta, name='anular_venta'),
    path('asesor/', views.asesor_experto, name='asesor'),
    path('producto/<int:producto_id>/', views.detalle_producto, name='detalle_producto'),
    path('reportes/ventas/', views.reporte_ventas, name='reporte_ventas'),
    path('reportes/stock/', views.reporte_stock_bajo, name='reporte_stock_bajo'),
    path('reportes/estadisticas/', views.dashboard_estadisticas, name='dashboard_estadisticas'),
]