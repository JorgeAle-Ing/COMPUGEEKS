from django.core.management.base import BaseCommand
from django.db import transaction

from apps.catalog.models import Brand, Category, Product, TargetProfile


PROFILE_DESCRIPTIONS = {
    'Gamers': 'Equipos y componentes para juegos en distintas resoluciones.',
    'Estudiantes (Colegio)': 'Opciones accesibles para clases y tareas escolares.',
    'Universitarios': 'Equipos para estudio, investigación y productividad.',
    'Ingeniería / Programación': 'Hardware para desarrollo, simulación y trabajo técnico.',
    'Diseño Gráfico / Arquitectura': 'Componentes y equipos para creación visual y modelado.',
    'Oficina / Corporativo': 'Equipos confiables para productividad y trabajo diario.',
    'Creadores de Contenido': 'Hardware para edición, streaming y producción multimedia.',
    'Técnicos IT': 'Herramientas y componentes para soporte y mantenimiento.',
    'Hogar / Casual': 'Productos para uso general, entretenimiento y hogar.',
}


# category, sku, name, brand, price, stock, socket, ram_type, watts, profiles
PRODUCTS = (
    ('Procesador', 'CPU-AMD-R5-5500', 'Ryzen 5 5500 3.6GHz', 'AMD', '389.00', 12, 'AM4', 'DDR4', 65, ('Gamers', 'Universitarios')),
    ('Procesador', 'CPU-AMD-R7-5800X', 'Ryzen 7 5800X 3.8GHz', 'AMD', '829.00', 7, 'AM4', 'DDR4', 105, ('Gamers', 'Creadores de Contenido')),
    ('Procesador', 'CPU-AMD-R5-8600G', 'Ryzen 5 8600G 4.3GHz', 'AMD', '999.00', 8, 'AM5', 'DDR5', 65, ('Gamers', 'Hogar / Casual')),
    ('Procesador', 'CPU-AMD-R9-7900', 'Ryzen 9 7900 3.7GHz', 'AMD', '1799.00', 4, 'AM5', 'DDR5', 65, ('Creadores de Contenido', 'Ingeniería / Programación')),
    ('Procesador', 'CPU-AMD-R7-9700X', 'Ryzen 7 9700X 3.8GHz', 'AMD', '1699.00', 5, 'AM5', 'DDR5', 65, ('Gamers', 'Creadores de Contenido')),
    ('Procesador', 'CPU-INTEL-I3-12100F', 'Core i3-12100F 3.3GHz', 'Intel', '399.00', 10, 'LGA1700', 'DDR4', 58, ('Estudiantes (Colegio)', 'Oficina / Corporativo')),
    ('Procesador', 'CPU-INTEL-I5-14400F', 'Core i5-14400F 2.5GHz', 'Intel', '799.00', 9, 'LGA1700', 'DDR5', 65, ('Gamers', 'Ingeniería / Programación')),
    ('Procesador', 'CPU-INTEL-I7-14700K', 'Core i7-14700K 3.4GHz', 'Intel', '1899.00', 4, 'LGA1700', 'DDR5', 125, ('Gamers', 'Creadores de Contenido')),
    ('Procesador', 'CPU-INTEL-U5-245K', 'Core Ultra 5 245K 4.2GHz', 'Intel', '1649.00', 5, 'LGA1851', 'DDR5', 125, ('Gamers', 'Ingeniería / Programación')),
    ('Procesador', 'CPU-INTEL-U7-265K', 'Core Ultra 7 265K 3.9GHz', 'Intel', '2399.00', 3, 'LGA1851', 'DDR5', 125, ('Creadores de Contenido', 'Diseño Gráfico / Arquitectura')),

    ('Placa Madre', 'MB-ASUS-A520M-K', 'Prime A520M-K AM4 DDR4', 'ASUS', '279.00', 8, 'AM4', 'DDR4', 0, ('Oficina / Corporativo', 'Estudiantes (Colegio)')),
    ('Placa Madre', 'MB-GIGABYTE-B550-AORUS', 'B550 AORUS Elite V2 AM4 DDR4', 'Gigabyte', '589.00', 6, 'AM4', 'DDR4', 0, ('Gamers', 'Creadores de Contenido')),
    ('Placa Madre', 'MB-MSI-B550-TOMAHAWK', 'MAG B550 Tomahawk AM4 DDR4', 'MSI', '679.00', 5, 'AM4', 'DDR4', 0, ('Gamers', 'Ingeniería / Programación')),
    ('Placa Madre', 'MB-ASUS-B650M-A', 'Prime B650M-A WiFi II AM5 DDR5', 'ASUS', '799.00', 7, 'AM5', 'DDR5', 0, ('Gamers', 'Universitarios')),
    ('Placa Madre', 'MB-GIGABYTE-X870-AORUS', 'X870 AORUS Elite WiFi7 AM5 DDR5', 'Gigabyte', '1499.00', 3, 'AM5', 'DDR5', 0, ('Gamers', 'Creadores de Contenido')),
    ('Placa Madre', 'MB-ASUS-B760M-D4', 'Prime B760M-A D4 LGA1700 DDR4', 'ASUS', '639.00', 6, 'LGA1700', 'DDR4', 0, ('Oficina / Corporativo', 'Universitarios')),
    ('Placa Madre', 'MB-MSI-B760P-DDR5', 'PRO B760-P WiFi LGA1700 DDR5', 'MSI', '859.00', 6, 'LGA1700', 'DDR5', 0, ('Gamers', 'Ingeniería / Programación')),
    ('Placa Madre', 'MB-ASUS-Z790-PRO', 'TUF Gaming Z790-Pro WiFi LGA1700 DDR5', 'ASUS', '1499.00', 3, 'LGA1700', 'DDR5', 0, ('Gamers', 'Creadores de Contenido')),
    ('Placa Madre', 'MB-ASUS-Z890-P', 'Prime Z890-P WiFi LGA1851 DDR5', 'ASUS', '1299.00', 4, 'LGA1851', 'DDR5', 0, ('Ingeniería / Programación', 'Creadores de Contenido')),

    ('Memoria RAM', 'RAM-KINGSTON-8-DDR4', 'Fury Beast 8GB 3200MHz DDR4', 'Kingston', '99.00', 20, 'NA', 'DDR4', 0, ('Oficina / Corporativo', 'Estudiantes (Colegio)')),
    ('Memoria RAM', 'RAM-CRUCIAL-16-DDR4', 'Pro 16GB (2x8GB) 3200MHz DDR4', 'Crucial', '189.00', 15, 'NA', 'DDR4', 0, ('Universitarios', 'Oficina / Corporativo')),
    ('Memoria RAM', 'RAM-GSKILL-32-DDR4', 'Ripjaws V 32GB (2x16GB) 3600MHz DDR4', 'G.Skill', '329.00', 10, 'NA', 'DDR4', 0, ('Gamers', 'Ingeniería / Programación')),
    ('Memoria RAM', 'RAM-CORSAIR-64-DDR4', 'Vengeance LPX 64GB (2x32GB) 3200MHz DDR4', 'Corsair', '629.00', 6, 'NA', 'DDR4', 0, ('Creadores de Contenido', 'Ingeniería / Programación')),
    ('Memoria RAM', 'RAM-KINGSTON-16-DDR5', 'Fury Beast 16GB 5600MHz DDR5', 'Kingston', '249.00', 14, 'NA', 'DDR5', 0, ('Universitarios', 'Oficina / Corporativo')),
    ('Memoria RAM', 'RAM-CORSAIR-32-DDR5', 'Vengeance 32GB (2x16GB) 6000MHz DDR5', 'Corsair', '489.00', 12, 'NA', 'DDR5', 0, ('Gamers', 'Creadores de Contenido')),
    ('Memoria RAM', 'RAM-GSKILL-64-DDR5', 'Trident Z5 Neo 64GB (2x32GB) 6000MHz DDR5', 'G.Skill', '999.00', 6, 'NA', 'DDR5', 0, ('Ingeniería / Programación', 'Creadores de Contenido')),
    ('Memoria RAM', 'RAM-KINGSTON-96-DDR5', 'Fury Beast 96GB (2x48GB) 6400MHz DDR5', 'Kingston', '1599.00', 3, 'NA', 'DDR5', 0, ('Diseño Gráfico / Arquitectura', 'Creadores de Contenido')),

    ('Tarjeta de Video', 'GPU-MSI-RTX3050-6', 'GeForce RTX 3050 Ventus 2X 6GB', 'MSI', '899.00', 7, 'NA', 'NA', 70, ('Gamers', 'Estudiantes (Colegio)')),
    ('Tarjeta de Video', 'GPU-ASUS-RTX4060-8', 'Dual GeForce RTX 4060 OC 8GB', 'ASUS', '1499.00', 8, 'NA', 'NA', 115, ('Gamers', 'Creadores de Contenido')),
    ('Tarjeta de Video', 'GPU-GIGABYTE-RTX4070TI-16', 'GeForce RTX 4070 Ti SUPER Gaming OC 16GB', 'Gigabyte', '3999.00', 3, 'NA', 'NA', 285, ('Gamers', 'Diseño Gráfico / Arquitectura')),
    ('Tarjeta de Video', 'GPU-MSI-RTX5070-12', 'GeForce RTX 5070 Ventus 2X 12GB', 'MSI', '3399.00', 5, 'NA', 'NA', 250, ('Gamers', 'Creadores de Contenido')),
    ('Tarjeta de Video', 'GPU-ASUS-RTX5080-16', 'GeForce RTX 5080 TUF Gaming 16GB', 'ASUS', '6299.00', 2, 'NA', 'NA', 360, ('Gamers', 'Diseño Gráfico / Arquitectura')),
    ('Tarjeta de Video', 'GPU-ASROCK-RX7600-8', 'Radeon RX 7600 Challenger 8GB', 'ASRock', '1299.00', 6, 'NA', 'NA', 165, ('Gamers', 'Universitarios')),
    ('Tarjeta de Video', 'GPU-SAPPHIRE-RX7800XT-16', 'Radeon RX 7800 XT Pulse 16GB', 'Sapphire', '2799.00', 4, 'NA', 'NA', 263, ('Gamers', 'Creadores de Contenido')),
    ('Tarjeta de Video', 'GPU-XFX-RX7900GRE-16', 'Radeon RX 7900 GRE 16GB', 'XFX', '3399.00', 3, 'NA', 'NA', 260, ('Gamers', 'Diseño Gráfico / Arquitectura')),
    ('Tarjeta de Video', 'GPU-INTEL-ARC-B580-12', 'Arc B580 Limited Edition 12GB', 'Intel', '1399.00', 5, 'NA', 'NA', 190, ('Gamers', 'Universitarios')),

    ('Fuente de Poder', 'PSU-COOLERMASTER-550', 'MWE 550 Bronze V2 550W 80 Plus Bronze', 'Cooler Master', '229.00', 10, 'NA', 'NA', 550, ('Oficina / Corporativo', 'Estudiantes (Colegio)')),
    ('Fuente de Poder', 'PSU-CORSAIR-650', 'RM650e 650W 80 Plus Gold Modular', 'Corsair', '379.00', 8, 'NA', 'NA', 650, ('Gamers', 'Universitarios')),
    ('Fuente de Poder', 'PSU-MSI-750', 'MAG A750BN PCIE5 750W 80 Plus Bronze', 'MSI', '329.00', 9, 'NA', 'NA', 750, ('Gamers', 'Ingeniería / Programación')),
    ('Fuente de Poder', 'PSU-SEASONIC-850', 'Focus GX-850 850W 80 Plus Gold Modular', 'Seasonic', '619.00', 6, 'NA', 'NA', 850, ('Gamers', 'Creadores de Contenido')),
    ('Fuente de Poder', 'PSU-CORSAIR-1000', 'RM1000e 1000W 80 Plus Gold Modular', 'Corsair', '799.00', 5, 'NA', 'NA', 1000, ('Gamers', 'Diseño Gráfico / Arquitectura')),
    ('Fuente de Poder', 'PSU-THERMALTAKE-1200', 'Toughpower GF A3 1200W 80 Plus Gold', 'Thermaltake', '1199.00', 3, 'NA', 'NA', 1200, ('Creadores de Contenido', 'Diseño Gráfico / Arquitectura')),
    ('Fuente de Poder', 'PSU-COOLERMASTER-650', 'V650 Gold V2 650W Full Modular', 'Cooler Master', '449.00', 6, 'NA', 'NA', 650, ('Gamers', 'Universitarios')),

    ('Gabinete', 'CASE-NZXT-H6FLOW', 'H6 Flow RGB Mid-Tower Panorámico', 'NZXT', '629.00', 4, 'NA', 'NA', 0, ('Gamers', 'Creadores de Contenido')),
    ('Gabinete', 'CASE-CORSAIR-3000D', '3000D Airflow Mid-Tower Negro', 'Corsair', '329.00', 8, 'NA', 'NA', 0, ('Gamers', 'Universitarios')),
    ('Gabinete', 'CASE-COOLERMASTER-MASTERBOX', 'MasterBox Q300L V2 Micro-ATX', 'Cooler Master', '249.00', 7, 'NA', 'NA', 0, ('Oficina / Corporativo', 'Estudiantes (Colegio)')),
    ('Gabinete', 'CASE-LIANLI-LANCOOL', 'Lancool 216 RGB Mid-Tower', 'Lian Li', '599.00', 4, 'NA', 'NA', 0, ('Gamers', 'Creadores de Contenido')),
    ('Gabinete', 'CASE-THERMALTAKE-V250', 'V250 TG ARGB Mid-Tower', 'Thermaltake', '359.00', 6, 'NA', 'NA', 0, ('Gamers', 'Universitarios')),
    ('Gabinete', 'CASE-DEEPCOOL-CH370', 'CH370 Micro-ATX Blanco', 'DeepCool', '289.00', 5, 'NA', 'NA', 0, ('Hogar / Casual', 'Universitarios')),

    ('Almacenamiento', 'SSD-CRUCIAL-P3PLUS-1TB', 'P3 Plus 1TB NVMe PCIe 4.0 M.2', 'Crucial', '269.00', 12, 'NA', 'NA', 0, ('Gamers', 'Universitarios')),
    ('Almacenamiento', 'SSD-SAMSUNG-990EVO-1TB', '990 EVO 1TB NVMe M.2 SSD', 'Samsung', '399.00', 8, 'NA', 'NA', 0, ('Creadores de Contenido', 'Ingeniería / Programación')),
    ('Almacenamiento', 'SSD-WD-BLACK-SN850X-2TB', 'Black SN850X 2TB NVMe PCIe 4.0', 'Western Digital', '749.00', 5, 'NA', 'NA', 0, ('Gamers', 'Creadores de Contenido')),
    ('Almacenamiento', 'SSD-KINGSTON-KC3000-2TB', 'KC3000 2TB NVMe PCIe 4.0 M.2', 'Kingston', '699.00', 5, 'NA', 'NA', 0, ('Diseño Gráfico / Arquitectura', 'Creadores de Contenido')),
    ('Almacenamiento', 'SSD-CRUCIAL-MX500-1TB', 'MX500 1TB SATA 2.5 pulgadas', 'Crucial', '329.00', 7, 'NA', 'NA', 0, ('Oficina / Corporativo', 'Técnicos IT')),
    ('Almacenamiento', 'SSD-SAMSUNG-870EVO-500', '870 EVO 500GB SATA 2.5 pulgadas', 'Samsung', '229.00', 9, 'NA', 'NA', 0, ('Estudiantes (Colegio)', 'Técnicos IT')),
    ('Almacenamiento', 'HDD-WD-BLUE-2TB', 'Blue 2TB 7200RPM SATA 3.5 pulgadas', 'Western Digital', '269.00', 10, 'NA', 'NA', 0, ('Oficina / Corporativo', 'Hogar / Casual')),
    ('Almacenamiento', 'HDD-SEAGATE-BARRACUDA-4TB', 'BarraCuda 4TB 5400RPM SATA 3.5 pulgadas', 'Seagate', '399.00', 6, 'NA', 'NA', 0, ('Creadores de Contenido', 'Oficina / Corporativo')),
    ('Almacenamiento', 'SSD-KINGSTON-XS1000-1TB', 'XS1000 1TB SSD Externo USB-C', 'Kingston', '389.00', 7, 'NA', 'NA', 0, ('Universitarios', 'Creadores de Contenido')),
    ('Almacenamiento', 'SSD-SANDISK-EXTREME-1TB', 'Extreme Portable 1TB USB-C', 'SanDisk', '459.00', 5, 'NA', 'NA', 0, ('Creadores de Contenido', 'Técnicos IT')),

    ('Laptops & Notebooks', 'LAP-ASUS-VIVOBOOK-R5', 'Vivobook 15 Ryzen 5 7520U 16GB 512GB', 'ASUS', '2399.00', 6, 'NA', 'NA', 0, ('Universitarios', 'Oficina / Corporativo')),
    ('Laptops & Notebooks', 'LAP-LENOVO-THINKBOOK-I5', 'ThinkBook 14 Core i5 16GB 512GB SSD', 'Lenovo', '2999.00', 4, 'NA', 'NA', 0, ('Oficina / Corporativo', 'Ingeniería / Programación')),
    ('Laptops & Notebooks', 'LAP-HP-250-G10', '250 G10 Core i5 16GB 512GB SSD', 'HP', '2599.00', 5, 'NA', 'NA', 0, ('Oficina / Corporativo', 'Universitarios')),
    ('Laptops & Notebooks', 'LAP-DELL-INSPIRON-I5', 'Inspiron 15 Core i5 16GB 512GB SSD', 'Dell', '2899.00', 4, 'NA', 'NA', 0, ('Oficina / Corporativo', 'Universitarios')),
    ('Laptops & Notebooks', 'LAP-ACER-NITRO-V15', 'Nitro V 15 RTX 4050 16GB 512GB', 'Acer', '3699.00', 3, 'NA', 'NA', 0, ('Gamers', 'Ingeniería / Programación')),
    ('Laptops & Notebooks', 'LAP-LENOVO-LOQ-15', 'LOQ 15 RTX 4060 16GB 512GB SSD', 'Lenovo', '4299.00', 3, 'NA', 'NA', 0, ('Gamers', 'Creadores de Contenido')),
    ('Laptops & Notebooks', 'LAP-ASUS-TUF-A15', 'TUF Gaming A15 RTX 4060 16GB 1TB SSD', 'ASUS', '4599.00', 2, 'NA', 'NA', 0, ('Gamers', 'Creadores de Contenido')),
    ('Laptops & Notebooks', 'LAP-APPLE-MBA-M3', 'MacBook Air 13 M3 16GB 512GB', 'Apple', '6299.00', 2, 'NA', 'NA', 0, ('Universitarios', 'Creadores de Contenido')),

    ('PCs de Escritorio / Workstations', 'PC-HP-PRODESK-400', 'ProDesk 400 G9 Core i5 16GB 512GB', 'HP', '3199.00', 3, 'NA', 'NA', 0, ('Oficina / Corporativo', 'Universitarios')),
    ('PCs de Escritorio / Workstations', 'PC-LENOVO-THINKCENTRE-M70', 'ThinkCentre M70q Tiny Core i5 16GB 512GB', 'Lenovo', '3399.00', 3, 'NA', 'NA', 0, ('Oficina / Corporativo', 'Hogar / Casual')),
    ('PCs de Escritorio / Workstations', 'PC-ASUS-ROG-G16CH', 'ROG G16CH Core i7 RTX 4060 32GB 1TB', 'ASUS', '6999.00', 2, 'NA', 'NA', 0, ('Gamers', 'Creadores de Contenido')),
    ('PCs de Escritorio / Workstations', 'PC-DELL-XPS-8960', 'XPS Desktop Core i7 32GB 1TB SSD', 'Dell', '7499.00', 2, 'NA', 'NA', 0, ('Ingeniería / Programación', 'Diseño Gráfico / Arquitectura')),
    ('PCs de Escritorio / Workstations', 'PC-ACER-PREDATOR-ORION', 'Predator Orion Core i7 RTX 4070 32GB', 'Acer', '8299.00', 2, 'NA', 'NA', 0, ('Gamers', 'Creadores de Contenido')),

    ('Periféricos & Accesorios', 'PERI-ASUS-VG27AQ', 'TUF Gaming VG27AQ 27 pulgadas QHD 165Hz', 'ASUS', '1399.00', 5, 'NA', 'NA', 0, ('Gamers', 'Ingeniería / Programación')),
    ('Periféricos & Accesorios', 'PERI-DELL-P2425H', 'P2425H 24 pulgadas IPS Full HD', 'Dell', '749.00', 6, 'NA', 'NA', 0, ('Oficina / Corporativo', 'Universitarios')),
    ('Periféricos & Accesorios', 'PERI-SAMSUNG-ODYSSEY-G5', 'Odyssey G5 27 pulgadas QHD 165Hz', 'Samsung', '1199.00', 4, 'NA', 'NA', 0, ('Gamers', 'Creadores de Contenido')),
    ('Periféricos & Accesorios', 'PERI-LOGITECH-G502X', 'G502 X Mouse Gaming Óptico', 'Logitech', '279.00', 10, 'NA', 'NA', 0, ('Gamers', 'Universitarios')),
    ('Periféricos & Accesorios', 'PERI-LOGITECH-K380', 'Pebble Keys 2 K380s Bluetooth', 'Logitech', '169.00', 12, 'NA', 'NA', 0, ('Oficina / Corporativo', 'Estudiantes (Colegio)')),
    ('Periféricos & Accesorios', 'PERI-LOGITECH-H390', 'H390 Headset USB con micrófono', 'Logitech', '139.00', 10, 'NA', 'NA', 0, ('Oficina / Corporativo', 'Universitarios')),
    ('Periféricos & Accesorios', 'PERI-HYPERX-CLOUD-III', 'Cloud III Headset Gaming', 'HyperX', '369.00', 7, 'NA', 'NA', 0, ('Gamers', 'Creadores de Contenido')),
    ('Periféricos & Accesorios', 'PERI-RAZER-BLACKSHARK', 'BlackShark V2 X Headset Gaming', 'Razer', '229.00', 8, 'NA', 'NA', 0, ('Gamers', 'Universitarios')),
    ('Periféricos & Accesorios', 'PERI-ELGATO-STREAMDECK', 'Stream Deck MK.2 15 teclas', 'Elgato', '699.00', 4, 'NA', 'NA', 0, ('Creadores de Contenido', 'Técnicos IT')),
    ('Periféricos & Accesorios', 'PERI-AOC-24G4', '24G4 24 pulgadas Full HD 180Hz', 'AOC', '649.00', 5, 'NA', 'NA', 0, ('Gamers', 'Estudiantes (Colegio)')),

    ('Herramientas & Repuestos', 'TOOL-ARCTIC-MX6', 'MX-6 Pasta Térmica 4g', 'ARCTIC', '39.00', 20, 'NA', 'NA', 0, ('Técnicos IT', 'Gamers')),
    ('Herramientas & Repuestos', 'TOOL-IFIXIT-MORAY', 'Moray Precision Bit Set 32 piezas', 'iFixit', '119.00', 8, 'NA', 'NA', 0, ('Técnicos IT', 'Universitarios')),
    ('Herramientas & Repuestos', 'TOOL-IFIXIT-MANTA', 'Manta Driver Kit 112 puntas de precisión', 'iFixit', '329.00', 4, 'NA', 'NA', 0, ('Técnicos IT', 'Ingeniería / Programación')),
    ('Herramientas & Repuestos', 'TOOL-NOCTUA-NT-H2', 'NT-H2 Pasta Térmica 3.5g', 'Noctua', '59.00', 12, 'NA', 'NA', 0, ('Técnicos IT', 'Gamers')),
    ('Herramientas & Repuestos', 'TOOL-DEEPCOOL-FAN120', 'FC120 Ventilador ARGB 120mm', 'DeepCool', '49.00', 15, 'NA', 'NA', 0, ('Técnicos IT', 'Gamers')),
    ('Herramientas & Repuestos', 'TOOL-UGREEN-SATAUSB', 'Adaptador USB 3.0 a SATA para discos 2.5 pulgadas', 'UGREEN', '69.00', 10, 'NA', 'NA', 0, ('Técnicos IT', 'Oficina / Corporativo')),
)


class Command(BaseCommand):
    help = 'Agrega productos simulados y coherentes al catálogo de COMPUGEEKS.'

    @transaction.atomic
    def handle(self, *args, **options):
        categories = {
            name: Category.objects.get_or_create(name=name)[0]
            for name in {product[0] for product in PRODUCTS}
        }
        profiles = {
            name: TargetProfile.objects.get_or_create(
                name=name,
                defaults={'description': description},
            )[0]
            for name, description in PROFILE_DESCRIPTIONS.items()
        }
        brands = {}
        created_count = 0
        updated_count = 0

        for (
            category_name,
            sku,
            name,
            brand_name,
            price,
            stock,
            socket,
            ram_type,
            wattage,
            profile_names,
        ) in PRODUCTS:
            if brand_name not in brands:
                brands[brand_name] = Brand.objects.get_or_create(
                    name=brand_name
                )[0]

            product, created = Product.objects.update_or_create(
                barcode=f'CG-DEMO-{sku}',
                defaults={
                    'name': name,
                    'category': categories[category_name],
                    'brand': brands[brand_name],
                    'description': (
                        f'Dato simulado para pruebas de catálogo. '
                        f'{name}. Precio y existencias referenciales en soles.'
                    ),
                    'price': price,
                    'stock_general': stock,
                    'is_active': True,
                    'socket': socket,
                    'ram_type': ram_type,
                    'power_wattage': wattage,
                },
            )
            product.target_profiles.set(
                profiles[profile_name] for profile_name in profile_names
            )
            if created:
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(self.style.SUCCESS(
            f'Catálogo simulado listo: {created_count} productos creados, '
            f'{updated_count} actualizados; los productos existentes se conservaron.'
        ))
