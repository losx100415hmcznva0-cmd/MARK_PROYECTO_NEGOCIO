from decimal import Decimal, InvalidOperation
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Count, F, Sum
from django.views.decorators.http import require_POST
from .models import Categoria, Producto, Cliente, Venta, DetalleVenta
from .forms import CategoriaForm, ProductoForm, ClienteForm
from datetime import date
from django.utils import timezone

# INICIO
def inicio(request):
    productos = Producto.objects.filter(activo=True)
    categorias = Categoria.objects.all()
    return render(request, 'tienda/inicio.html', {
        'productos': productos,
        'categorias': categorias
    })

# CATEGORÍAS (CRUD)
def lista_categorias(request):
    categorias = Categoria.objects.all()
    return render(request, 'tienda/categorias/lista.html', {'categorias': categorias})

@login_required
def crear_categoria(request):
    if request.method == 'POST':
        form = CategoriaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoría creada correctamente.')
            return redirect('lista_categorias')
    else:
        form = CategoriaForm()
    return render(request, 'tienda/categorias/form.html', {'form': form, 'titulo': 'Crear Categoría'})

@login_required
def editar_categoria(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk)
    if request.method == 'POST':
        form = CategoriaForm(request.POST, instance=categoria)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoría actualizada correctamente.')
            return redirect('lista_categorias')
    else:
        form = CategoriaForm(instance=categoria)
    return render(request, 'tienda/categorias/form.html', {'form': form, 'titulo': 'Editar Categoría'})

@login_required
def eliminar_categoria(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk)
    if request.method == 'POST':
        categoria.delete()
        messages.success(request, 'Categoría eliminada correctamente.')
        return redirect('lista_categorias')
    return render(request, 'tienda/categorias/eliminar.html', {'categoria': categoria})

# PRODUCTOS (CRUD)
def lista_productos(request):
    productos = Producto.objects.all()
    return render(request, 'tienda/productos/lista.html', {'productos': productos})

@login_required
def crear_producto(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto creado correctamente.')
            return redirect('lista_productos')
    else:
        form = ProductoForm()
    return render(request, 'tienda/productos/form.html', {'form': form, 'titulo': 'Crear Producto'})

@login_required
def editar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        form = ProductoForm(request.POST, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto actualizado correctamente.')
            return redirect('lista_productos')
    else:
        form = ProductoForm(instance=producto)
    return render(request, 'tienda/productos/form.html', {'form': form, 'titulo': 'Editar Producto'})

@login_required
def eliminar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        producto.delete()
        messages.success(request, 'Producto eliminado correctamente.')
        return redirect('lista_productos')
    return render(request, 'tienda/productos/eliminar.html', {'producto': producto})

# CLIENTES (CRUD)
@login_required
def lista_clientes(request):
    clientes = Cliente.objects.all()
    return render(request, 'tienda/clientes/lista.html', {'clientes': clientes})

@login_required
def crear_cliente(request):
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente creado correctamente.')
            return redirect('lista_clientes')
    else:
        form = ClienteForm()
    return render(request, 'tienda/clientes/form.html', {'form': form, 'titulo': 'Crear Cliente'})

@login_required
def editar_cliente(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente actualizado correctamente.')
            return redirect('lista_clientes')
    else:
        form = ClienteForm(instance=cliente)
    return render(request, 'tienda/clientes/form.html', {'form': form, 'titulo': 'Editar Cliente'})

@login_required
def eliminar_cliente(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        cliente.delete()
        messages.success(request, 'Cliente eliminado correctamente.')
        return redirect('lista_clientes')
    return render(request, 'tienda/clientes/eliminar.html', {'cliente': cliente})

# DASHBOARD
@login_required
def dashboard(request):
    total_categorias = Categoria.objects.count()
    total_productos = Producto.objects.count()
    total_clientes = Cliente.objects.count()
    productos_activos = Producto.objects.filter(activo=True).count()
    productos_sin_stock = Producto.objects.filter(stock=0).count()

    # Valor total del inventario
    valor_inventario = Producto.objects.aggregate(
        total=Sum('precio')
    )['total'] or 0

    # Últimos 5 productos creados
    ultimos_productos = Producto.objects.order_by('-id')[:5]

    # Productos por categoría
    por_categoria = (
        Categoria.objects
        .annotate(num_productos=Count('producto'))
        .order_by('-num_productos')
    )

    context = {
        'total_categorias': total_categorias,
        'total_productos': total_productos,
        'total_clientes': total_clientes,
        'productos_activos': productos_activos,
        'productos_sin_stock': productos_sin_stock,
        'valor_inventario': valor_inventario,
        'ultimos_productos': ultimos_productos,
        'por_categoria': por_categoria,
    }
    return render(request, 'tienda/dashboard.html', context)

# PUNTO DE VENTA
# El carrito vive en la sesión: {"id_producto": cantidad}

def _carrito(request):
    return request.session.get('carrito', {})


def _lineas(request):
    carrito = _carrito(request)
    productos = Producto.objects.in_bulk([int(pk) for pk in carrito])
    lineas = []
    total = Decimal('0')
    for pk, cantidad in carrito.items():
        producto = productos.get(int(pk))
        if producto:
            importe = producto.precio * cantidad
            lineas.append({'producto': producto, 'cantidad': cantidad, 'importe': importe})
            total += importe
    return lineas, total


@login_required
def pos(request):
    lineas, total = _lineas(request)
    q = request.GET.get('q', '').strip()
    disponibles = Producto.objects.filter(activo=True, stock__gt=0)
    if q:
        disponibles = disponibles.filter(nombre__icontains=q)
    return render(request, 'tienda/pos.html', {
        'lineas': lineas,
        'total': total,
        'piezas': sum(l['cantidad'] for l in lineas),
        'productos': disponibles[:12],
        'q': q,
    })


@login_required
@require_POST
def pos_agregar(request, pk):
    producto = get_object_or_404(Producto, pk=pk, activo=True)
    carrito = _carrito(request)
    cantidad = carrito.get(str(pk), 0)
    if cantidad < producto.stock:
        carrito[str(pk)] = cantidad + 1
        request.session['carrito'] = carrito
    else:
        messages.warning(request, f'Solo hay {producto.stock} pzas de {producto.nombre}.')
    return redirect('pos')


@login_required
@require_POST
def pos_restar(request, pk):
    carrito = _carrito(request)
    cantidad = carrito.get(str(pk), 0) - 1
    if cantidad > 0:
        carrito[str(pk)] = cantidad
    else:
        carrito.pop(str(pk), None)
    request.session['carrito'] = carrito
    return redirect('pos')


@login_required
@require_POST
def pos_quitar(request, pk):
    carrito = _carrito(request)
    carrito.pop(str(pk), None)
    request.session['carrito'] = carrito
    return redirect('pos')


@login_required
@require_POST
def pos_vaciar(request):
    request.session['carrito'] = {}
    return redirect('pos')


@login_required
@require_POST
def pos_cobrar(request):
    lineas, total = _lineas(request)
    if not lineas:
        messages.error(request, 'La venta está vacía.')
        return redirect('pos')

    try:
        efectivo = Decimal(request.POST.get('efectivo', ''))
    except InvalidOperation:
        messages.error(request, 'Escribe un monto válido.')
        return redirect('pos')
    if not efectivo.is_finite() or efectivo < total:
        messages.error(request, 'El efectivo no cubre el total.')
        return redirect('pos')

    for l in lineas:
        if l['producto'].stock < l['cantidad']:
            messages.error(request, f"Stock insuficiente de {l['producto'].nombre}.")
            return redirect('pos')

    with transaction.atomic():
        venta = Venta.objects.create(total=total, efectivo=efectivo, cambio=efectivo - total)
        for l in lineas:
            p = l['producto']
            DetalleVenta.objects.create(
                venta=venta, producto=p, nombre=p.nombre,
                cantidad=l['cantidad'], precio=p.precio,
            )
            Producto.objects.filter(pk=p.pk).update(stock=F('stock') - l['cantidad'])

    request.session['carrito'] = {}
    return redirect('ticket', pk=venta.pk)


@login_required
def ticket(request, pk):
    venta = get_object_or_404(Venta, pk=pk)
    return render(request, 'tienda/ticket.html', {'venta': venta})

@login_required
def historial_ventas(request):
    hoy = timezone.localdate()

    def leer_fecha(nombre):
        try:
            return date.fromisoformat(request.GET.get(nombre, ''))
        except ValueError:
            return hoy

    desde, hasta = leer_fecha('desde'), leer_fecha('hasta')
    if desde > hasta:
        desde, hasta = hasta, desde

    ventas = Venta.objects.filter(
        fecha__date__gte=desde, fecha__date__lte=hasta
    ).prefetch_related('detalles')
    resumen = ventas.aggregate(total=Sum('total'), num=Count('id'))

    return render(request, 'tienda/ventas/historial.html', {
        'ventas': ventas,
        'desde': desde,
        'hasta': hasta,
        'total': resumen['total'] or 0,
        'num': resumen['num'],
    })