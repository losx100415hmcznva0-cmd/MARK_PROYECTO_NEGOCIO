from django.urls import path
from . import views

urlpatterns = [
    # Inicio
    path('', views.inicio, name='inicio'),
    # Categorías
    path('categorias/', views.lista_categorias, name='lista_categorias'),
    path('categorias/crear/', views.crear_categoria, name='crear_categoria'),
    path(
        'categorias/editar/<int:pk>/',
        views.editar_categoria,
        name='editar_categoria',
    ),
    path(
        'categorias/eliminar/<int:pk>/',
        views.eliminar_categoria,
        name='eliminar_categoria',
    ),
    # Productos
    path('productos/', views.lista_productos, name='lista_productos'),
    path('productos/crear/', views.crear_producto, name='crear_producto'),
    path(
        'productos/editar/<int:pk>/',
        views.editar_producto,
        name='editar_producto',
    ),
    path(
        'productos/eliminar/<int:pk>/',
        views.eliminar_producto,
        name='eliminar_producto',
    ),
    # Clientes
    path('clientes/', views.lista_clientes, name='lista_clientes'),
    path('clientes/crear/', views.crear_cliente, name='crear_cliente'),
    path(
        'clientes/editar/<int:pk>/',
        views.editar_cliente,
        name='editar_cliente',
    ),
    path(
        'clientes/eliminar/<int:pk>/',
        views.eliminar_cliente,
        name='eliminar_cliente',
    ),
    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    # Punto de venta
    path('pos/', views.pos, name='pos'),
    path('pos/agregar/<int:pk>/', views.pos_agregar, name='pos_agregar'),
    path('pos/restar/<int:pk>/', views.pos_restar, name='pos_restar'),
    path('pos/quitar/<int:pk>/', views.pos_quitar, name='pos_quitar'),
    path('pos/vaciar/', views.pos_vaciar, name='pos_vaciar'),
    path('pos/cobrar/', views.pos_cobrar, name='pos_cobrar'),
    path('ticket/<int:pk>/', views.ticket, name='ticket'),

    # Punto de venta y ventas
    path('pos/', views.pos, name='pos'),
    path('pos/agregar/<int:pk>/', views.pos_agregar, name='pos_agregar'),
    path('pos/restar/<int:pk>/', views.pos_restar, name='pos_restar'),
    path('pos/quitar/<int:pk>/', views.pos_quitar, name='pos_quitar'),
    path('pos/vaciar/', views.pos_vaciar, name='pos_vaciar'),
    path('pos/cobrar/', views.pos_cobrar, name='pos_cobrar'),
    path('ticket/<int:pk>/', views.ticket, name='ticket'),
    path('ventas/', views.historial_ventas, name='historial_ventas'),

] 