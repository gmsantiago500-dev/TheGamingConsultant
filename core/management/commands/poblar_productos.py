from django.core.management.base import BaseCommand
from core.models import Producto, Categoria
import random

class Command(BaseCommand):
    help = 'Puebla la base de datos con 77 productos gaming realistas para el catálogo y el asesor'

    def handle(self, *args, **kwargs):
        self.stdout.write("Iniciando población de la base de datos con 77 productos...")

        # 1. Crear Categorías si no existen
        cat_sobremesa, _ = Categoria.objects.get_or_create(nombre="PC Sobremesa")
        cat_portatil, _ = Categoria.objects.get_or_create(nombre="Portátiles Gaming")

        # 2. Definir los "bloques" de componentes actualizados (2025-2026)
        # CPUs Intel (13ª, 14ª gen, Core Ultra Serie 1 y 2)
        cpus_intel = [
            "Intel Core i5-13400F", "Intel Core i7-13700K", "Intel Core i9-13900K",
            "Intel Core i5-14600K", "Intel Core i7-14700K", "Intel Core i9-14900K",
            "Intel Core Ultra 5 125H", "Intel Core Ultra 7 155H", "Intel Core Ultra 9 185H",
            "Intel Core Ultra 5 225H", "Intel Core Ultra 7 265H", "Intel Core Ultra 9 285H"
        ]
        # CPUs AMD (Ryzen 7000, 8000 y 9000 series, incluyendo X3D)
        cpus_amd = [
            "AMD Ryzen 5 7600X", "AMD Ryzen 7 7800X3D", "AMD Ryzen 9 7950X3D",
            "AMD Ryzen 5 8600G", "AMD Ryzen 7 8700G",
            "AMD Ryzen 5 9600X", "AMD Ryzen 7 9700X", "AMD Ryzen 7 9800X3D", "AMD Ryzen 9 9950X3D"
        ]

        # GPUs NVIDIA (RTX 40 y 50 Series)
        gpus_nvidia_alta = ["NVIDIA RTX 4080 SUPER", "NVIDIA RTX 4090", "NVIDIA RTX 5080", "NVIDIA RTX 5090"]
        gpus_nvidia_media = ["NVIDIA RTX 4060 Ti", "NVIDIA RTX 4070 SUPER", "NVIDIA RTX 5060 Ti", "NVIDIA RTX 5070"]
        gpus_nvidia_baja = ["NVIDIA RTX 3050", "NVIDIA RTX 4060", "NVIDIA RTX 5050", "NVIDIA RTX 5060"]

        # GPUs AMD (Radeon RX 7000 y 9000 Series)
        gpus_amd_alta = ["AMD Radeon RX 7900 XTX", "AMD Radeon RX 9070 XT"]
        gpus_amd_media = ["AMD Radeon RX 7700 XT", "AMD Radeon RX 7800 XT", "AMD Radeon RX 9070"]
        gpus_amd_baja = ["AMD Radeon RX 7600", "AMD Radeon RX 9060 XT"]

        # Combinamos todas las GPUs para facilidad de uso
        todas_gpus_alta = gpus_nvidia_alta + gpus_amd_alta
        todas_gpus_media = gpus_nvidia_media + gpus_amd_media
        todas_gpus_baja = gpus_nvidia_baja + gpus_amd_baja
        todas_gpus = todas_gpus_alta + todas_gpus_media + todas_gpus_baja

        rams = ["16GB DDR4", "32GB DDR4", "16GB DDR5", "32GB DDR5", "64GB DDR5"]

        # Marcas (Añadimos algunas nuevas como Alienware, GALLERIA, etc.)
        marcas_sobremesa = ["OMEN by HP", "Lenovo Legion Tower", "ASUS ROG Strix", "MSI Infinite", "AORUS", "Alienware Aurora", "GALLERIA", "Custom Build"]
        marcas_portatil = ["ASUS ROG Zephyrus", "MSI Katana", "Lenovo Legion 5", "Acer Nitro 5", "HP Victus", "Razer Blade", "Alienware m16", "GIGABYTE AORUS"]

        productos_creados = 0

        # Función auxiliar para calcular el precio (mejorada para componentes más nuevos)
        def calcular_precio(gpu, cpu, ram, formato):
            precio_base = 600
            if gpu in todas_gpus_alta: precio_base += 1200
            elif gpu in todas_gpus_media: precio_base += 500
            elif gpu in todas_gpus_baja: precio_base += 200

            if "i9" in cpu or "Ryzen 9" in cpu or "Ultra 9" in cpu: precio_base += 600
            elif "i7" in cpu or "Ryzen 7" in cpu or "Ultra 7" in cpu: precio_base += 300
            elif "Ryzen 5" in cpu or "Ultra 5" in cpu: precio_base += 150
            
            if "32GB" in ram: precio_base += 150
            if "64GB" in ram: precio_base += 350

            if formato == 'portatil': precio_base += 250 # Los portátiles son más caros
            
            # Añadir algo de aleatoriedad al precio final para que no sea exacto
            return precio_base + random.randint(-80, 200)

        # 3. Generar 40 PCs de Sobremesa (aprox. la mitad)
        for i in range(1, 41):
            # Elegimos componentes aleatorios de nuestras listas
            cpu = random.choice(cpus_intel + cpus_amd)
            gpu = random.choice(todas_gpus) # Mezcla total de GPUs
            ram = random.choice(rams)
            marca = random.choice(marcas_sobremesa)
            
            nombre = f"{marca} Gamer {i}"
            precio = calcular_precio(gpu, cpu, ram, 'sobremesa')
            
            Producto.objects.create(
                nombre=nombre,
                categoria=cat_sobremesa,
                cpu=cpu,
                gpu=gpu,
                ram=ram,
                formato='sobremesa',
                precio=precio,
                stock=random.randint(3, 15)
            )
            productos_creados += 1

        # 4. Generar 35 Portátiles (aprox. la otra mitad)
        for i in range(1, 36):
            cpu = random.choice(cpus_intel + cpus_amd)
            # Para portátiles, priorizamos GPUs de gama media y baja (por temas de refrigeración)
            gpu = random.choice(todas_gpus_media + todas_gpus_baja) 
            ram = random.choice(rams)
            marca = random.choice(marcas_portatil)
            
            nombre = f"{marca} {i}"
            precio = calcular_precio(gpu, cpu, ram, 'portatil')
            
            Producto.objects.create(
                nombre=nombre,
                categoria=cat_portatil,
                cpu=cpu,
                gpu=gpu,
                ram=ram,
                formato='portatil',
                precio=precio,
                stock=random.randint(3, 15)
            )
            productos_creados += 1

        self.stdout.write(self.style.SUCCESS(f'¡Éxito! Se han creado {productos_creados} productos en la base de datos (40 Sobremesa + 35 Portátiles).'))