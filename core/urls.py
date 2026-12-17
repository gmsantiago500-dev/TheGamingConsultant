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
    path('carrito/', views.ver_carrito, name='ver_carrito'),
    path('carrito/agregar/<int:producto_id>/', views.agregar_al_carrito, name='agregar_al_carrito'),
    path('carrito/eliminar/<int:producto_id>/', views.eliminar_del_carrito, name='eliminar_del_carrito'),
    path('checkout/', views.checkout, name='checkout'),
    path('compras/', views.lista_ordenes_compra, name='lista_ordenes_compra'),
    path('compras/recibir/<int:orden_id>/', views.recibir_orden_compra, name='recibir_orden_compra'),
    path('api/producto/<int:producto_id>/precio/', views.api_precio_producto, name='api_precio_producto'),
    path('mis-pedidos/', views.mis_pedidos, name='mis_pedidos'),
]