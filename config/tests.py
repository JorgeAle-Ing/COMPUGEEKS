from django.test import TestCase
from django.urls import reverse

from apps.catalog.models import Brand, Category, Product
from apps.inventory.models import ProductItem
from apps.pos.models import Sale, SaleDetail
from apps.rma.models import RmaTicket
from apps.users.models import CustomUser


class HomeAndSearchTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name='Procesador')
        self.brand = Brand.objects.create(name='AMD')
        self.product = Product.objects.create(
            name='Ryzen Demo Search Processor',
            category=self.category,
            brand=self.brand,
            price='699.00',
            stock_general=8,
            barcode='SEARCH-DEMO-001',
            socket='AM4',
            ram_type='DDR4',
            power_wattage=65,
        )

    def create_user(self, username, role):
        return CustomUser.objects.create_user(
            username=username,
            password='SecurePass123',
            role=role,
        )

    def test_home_shortcuts_link_to_real_role_allowed_pages(self):
        administrator = self.create_user('administrator', 'ADMIN')
        self.client.force_login(administrator)

        response = self.client.get(reverse('home'))

        for route in (
            'catalog:product_list',
            'builder:pc_builder',
            'inventory:index',
            'rma:rma_list',
            'pos:pos_terminal',
            'dashboard:index',
        ):
            with self.subTest(route=route):
                self.assertContains(response, reverse(route))
        self.assertContains(response, reverse('global_search'))
        self.assertNotContains(response, 'href="#"')

    def test_search_finds_products_without_exposing_internal_results(self):
        response = self.client.get(
            reverse('global_search'),
            {'q': 'Ryzen Demo Search'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.product.name)
        self.assertNotContains(response, 'Series / IMEI')
        self.assertNotContains(response, 'Ventas / clientes')

    def test_sales_staff_can_search_purchase_by_serial_not_full_rma(self):
        seller = self.create_user('seller', 'VENDEDOR')
        product_item = ProductItem.objects.create(
            product=self.product,
            serial_number='SERIAL-DEMO-123',
        )
        sale = Sale.objects.create(
            user=seller,
            customer_name='Cliente Demo',
        )
        SaleDetail.objects.create(
            sale=sale,
            product=self.product,
            serial_item=product_item,
            quantity=1,
            unit_price=self.product.price,
            subtotal=self.product.price,
        )
        ticket = RmaTicket.objects.create(
            customer_name='Cliente Demo',
            customer_phone='900000000',
            device_model=self.product.name,
            serial_number=product_item.serial_number,
            reported_issue='Falla de prueba',
        )
        self.client.force_login(seller)

        response = self.client.get(
            reverse('global_search'),
            {'q': product_item.serial_number},
        )

        self.assertContains(response, product_item.serial_number)
        self.assertContains(response, 'Cliente Demo')
        self.assertNotContains(response, ticket.ticket_code)

    def test_inventory_view_is_restricted_to_inventory_roles(self):
        warehouse_user = self.create_user('warehouse', 'ALMACEN')
        self.client.force_login(warehouse_user)
        response = self.client.get(reverse('inventory:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.product.name)

        seller = self.create_user('seller', 'VENDEDOR')
        self.client.force_login(seller)
        self.assertEqual(
            self.client.get(reverse('inventory:index')).status_code,
            403,
        )
