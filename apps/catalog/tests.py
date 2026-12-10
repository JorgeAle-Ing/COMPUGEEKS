from django.test import TestCase
from django.core.management import call_command

from apps.catalog.models import Product


class DemoCatalogSeedTests(TestCase):
    def test_seed_adds_compatible_products_and_is_repeatable(self):
        call_command('seed_demo_catalog', verbosity=0)

        seeded_products = Product.objects.filter(barcode__startswith='CG-DEMO-')
        initial_count = seeded_products.count()
        self.assertGreaterEqual(initial_count, 80)

        processors = seeded_products.filter(category__name='Procesador')
        self.assertTrue(processors.exists())
        for processor in processors:
            self.assertTrue(
                Product.objects.filter(
                    barcode__startswith='CG-DEMO-',
                    category__name='Placa Madre',
                    socket=processor.socket,
                    ram_type=processor.ram_type,
                ).exists(),
                f'No hay placa compatible para {processor.name}',
            )

        call_command('seed_demo_catalog', verbosity=0)
        self.assertEqual(
            Product.objects.filter(barcode__startswith='CG-DEMO-').count(),
            initial_count,
        )
