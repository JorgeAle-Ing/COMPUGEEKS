from django.test import TestCase
from django.urls import reverse

from apps.users.models import CustomUser
from apps.users.models import PasswordResetRequest
from apps.pos.models import Sale


class ModuleAccessTests(TestCase):
    def create_user(self, username, role):
        return CustomUser.objects.create_user(
            username=username,
            password='SecurePass123',
            role=role,
        )

    def test_module_access_is_limited_by_role(self):
        cases = (
            ('VENDEDOR', 'builder:pc_builder', 200),
            ('VENDEDOR', 'pos:pos_terminal', 200),
            ('VENDEDOR', 'dashboard:index', 403),
            ('ALMACEN', 'pos:pos_terminal', 403),
            ('TECNICO', 'rma:rma_list', 200),
            ('TECNICO', 'pos:pos_terminal', 403),
            ('POSTVENTA', 'rma:rma_list', 200),
            ('POSTVENTA', 'builder:pc_builder', 403),
            ('GERENTE', 'dashboard:index', 200),
        )

        for index, (role, route, expected_status) in enumerate(cases):
            with self.subTest(role=role, route=route):
                user = self.create_user(f'user{index}', role)
                self.client.force_login(user)
                response = self.client.get(reverse(route))
                self.assertEqual(response.status_code, expected_status)
                self.client.logout()

    def test_only_administrators_can_register_staff(self):
        response = self.client.get(reverse('users:register'))
        self.assertRedirects(
            response,
            f"{reverse('users:login')}?next={reverse('users:register')}",
        )

        manager = self.create_user('manager', 'GERENTE')
        self.client.force_login(manager)
        self.assertEqual(
            self.client.get(reverse('users:register')).status_code,
            403,
        )

        administrator = self.create_user('administrator', 'ADMIN')
        self.client.force_login(administrator)
        self.assertEqual(
            self.client.get(reverse('users:register')).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(reverse('users:user_list')).status_code,
            200,
        )

    def test_navigation_only_shows_permitted_modules(self):
        warehouse_user = self.create_user('warehouse', 'ALMACEN')
        self.client.force_login(warehouse_user)
        response = self.client.get(reverse('home'))

        self.assertContains(response, 'href="/catalog/"')
        self.assertContains(response, 'href="/inventory/"')
        self.assertNotContains(response, 'href="/builder/"')
        self.assertNotContains(response, 'href="/rma/"')
        self.assertNotContains(response, 'href="/pos/"')
        self.assertNotContains(response, 'href="/dashboard/"')

    def test_superusers_can_access_every_module(self):
        superuser = CustomUser.objects.create_superuser(
            username='root',
            password='SecurePass123',
        )
        self.client.force_login(superuser)

        for route in (
            'builder:pc_builder',
            'pos:pos_terminal',
            'rma:rma_list',
            'dashboard:index',
            'users:register',
        ):
            with self.subTest(route=route):
                self.assertEqual(
                    self.client.get(reverse(route)).status_code,
                    200,
                )


class UserAdministrationTests(TestCase):
    def create_user(self, username, role='VENDEDOR'):
        return CustomUser.objects.create_user(
            username=username,
            password='SecurePass123',
            role=role,
        )

    def login_as_admin(self):
        administrator = self.create_user('administrator', 'ADMIN')
        self.client.force_login(administrator)
        return administrator

    def test_login_offers_password_recovery_not_public_registration(self):
        response = self.client.get(reverse('users:login'))

        self.assertContains(response, reverse('users:password_reset_request'))
        self.assertNotContains(response, reverse('users:register'))

    def test_admin_can_create_edit_and_delete_accounts(self):
        self.login_as_admin()
        create_response = self.client.post(reverse('users:register'), {
            'username': 'newcashier',
            'email': 'cashier@example.com',
            'role': 'CAJERO',
            'phone': '987654321',
            'password1': 'StrongPassword456!',
            'password2': 'StrongPassword456!',
        })
        self.assertRedirects(create_response, reverse('users:user_list'))

        user = CustomUser.objects.get(username='newcashier')
        self.assertEqual(user.role, 'CAJERO')
        self.assertRedirects(
            self.client.post(
                reverse('users:user_edit', args=[user.pk]),
                {
                    'username': 'newcashier',
                    'email': 'cashier@example.com',
                    'first_name': 'Nuevo',
                    'last_name': 'Cajero',
                    'role': 'VENDEDOR',
                    'phone': '987654321',
                    'is_active': 'on',
                },
            ),
            reverse('users:user_list'),
        )
        user.refresh_from_db()
        self.assertEqual(user.role, 'VENDEDOR')
        self.assertEqual(user.first_name, 'Nuevo')

        self.assertEqual(
            self.client.get(reverse('users:user_delete', args=[user.pk])).status_code,
            200,
        )
        self.assertRedirects(
            self.client.post(reverse('users:user_delete', args=[user.pk])),
            reverse('users:user_list'),
        )
        self.assertFalse(CustomUser.objects.filter(pk=user.pk).exists())

    def test_accounts_with_sales_cannot_be_deleted(self):
        self.login_as_admin()
        seller = self.create_user('seller')
        Sale.objects.create(user=seller)

        response = self.client.post(
            reverse('users:user_delete', args=[seller.pk]),
        )

        self.assertRedirects(response, reverse('users:user_list'))
        self.assertTrue(CustomUser.objects.filter(pk=seller.pk).exists())

    def test_administrator_cannot_deactivate_own_account(self):
        administrator = self.login_as_admin()
        response = self.client.post(
            reverse('users:user_edit', args=[administrator.pk]),
            {
                'username': administrator.username,
                'email': administrator.email,
                'first_name': administrator.first_name,
                'last_name': administrator.last_name,
                'role': administrator.role,
                'phone': administrator.phone or '',
            },
        )

        self.assertEqual(response.status_code, 200)
        administrator.refresh_from_db()
        self.assertTrue(administrator.is_active)

    def test_password_reset_request_is_visible_and_can_be_resolved(self):
        user = self.create_user('forgotten')
        response = self.client.post(
            reverse('users:password_reset_request'),
            {'identifier': 'forgotten'},
        )
        self.assertRedirects(response, reverse('users:password_reset_request'))

        reset_request = PasswordResetRequest.objects.get()
        self.assertEqual(reset_request.requested_user, user)

        self.login_as_admin()
        self.assertContains(
            self.client.get(reverse('users:user_list')),
            'forgotten',
        )
        response = self.client.post(
            f"{reverse('users:user_password', args=[user.pk])}?request_id={reset_request.pk}",
            {
                'new_password1': 'ChangedPassword789!',
                'new_password2': 'ChangedPassword789!',
                'request_id': str(reset_request.pk),
            },
        )
        self.assertRedirects(response, reverse('users:user_list'))
        user.refresh_from_db()
        reset_request.refresh_from_db()
        self.assertTrue(user.check_password('ChangedPassword789!'))
        self.assertEqual(reset_request.status, 'RESOLVED')
        self.assertIsNotNone(reset_request.resolved_by)
