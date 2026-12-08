# Create your models here.

from django.db import models

class Organizacion(models.Model):
    nombre = models.CharField(max_length=100)
    cif = models.CharField(max_length=20)
    direccion = models.CharField(max_length=200)
    
    def __str__(self):
        return self.nombre

class Categoria(models.Model):
    nombre = models.CharField(max_length=100)
    
    def __str__(self):
        return self.nombre

class Producto(models.Model):
    nombre = models.CharField(max_length=100)
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE)
    cpu = models.CharField(max_length=50)
    gpu = models.CharField(max_length=50)
    ram = models.CharField(max_length=50)
    formato = models.CharField(max_length=20, choices=[('sobremesa', 'Sobremesa'), ('portatil', 'Portátil')], default='sobremesa')
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField()
    
    def __str__(self):
        return self.nombre

class Cliente(models.Model):
    nombre = models.CharField(max_length=100)
    dni = models.CharField(max_length=20, unique=True)
    email = models.EmailField()
    telefono = models.CharField(max_length=20)
    
    def __str__(self):
        return f"{self.nombre} ({self.dni})"

class Venta(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE)
    fecha = models.DateTimeField(auto_now_add=True)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    anulada = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Venta {self.id} - {self.cliente.nombre}"

class LineaVenta(models.Model):
    venta = models.ForeignKey(Venta, on_delete=models.CASCADE, related_name='lineas')
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    cantidad = models.IntegerField()
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    
    def __str__(self):
        return f"{self.cantidad}x {self.producto.nombre} (Venta {self.venta.id})"

class Recomendacion(models.Model):
    fecha = models.DateTimeField(auto_now_add=True)
    perfil_juego = models.CharField(max_length=100)
    presupuesto = models.DecimalField(max_digits=10, decimal_places=2)
    productos_sugeridos = models.TextField() 
    
    def __str__(self):
        return f"Recomendación {self.id} - {self.perfil_juego}"