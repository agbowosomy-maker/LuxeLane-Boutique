from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.catalog.models import Brand, Category, Product, ProductVariant
from apps.orders.models import Order, OrderItem
from apps.returns.models import ReturnRequest, ReturnRequestItem

User = get_user_model()


class AdminReturnAPITests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(email="admin@example.com", password="pwd")
        self.customer = User.objects.create_user(email="cust@example.com", password="pwd")

        self.brand = Brand.objects.create(name="Test Brand", slug="test-brand")
        self.category = Category.objects.create(name="Test Category", slug="test-category")

        # Create product and variant
        self.product = Product.objects.create(
            name="Test P",
            slug="test-p",
            price=1000,
            product_type=Product.ProductType.CLOTHING,
            brand=self.brand,
            category=self.category,
        )
        self.variant = ProductVariant.objects.create(
            product=self.product,
            sku="SKU-1",
            stock_quantity=10,
        )

        # Create order and item
        self.order = Order.objects.create(
            user=self.customer,
            email=self.customer.email,
            first_name="T",
            last_name="U",
            phone="1",
            delivery_method="STANDARD",
            subtotal=1000,
            total=1000,
            status=Order.Status.DELIVERED,
            payment_status=Order.PaymentStatus.PAID,
        )
        self.order_item = OrderItem.objects.create(
            order=self.order,
            product=self.product,
            variant=self.variant,
            product_name="Test P",
            unit_price_at_purchase=1000,
            quantity=2,
            line_total=2000,
        )

        # Create return request
        self.return_req = ReturnRequest.objects.create(
            order=self.order,
            customer=self.customer,
            customer_email=self.customer.email,
            request_type="RETURN",
            reason="Damaged",
            status=ReturnRequest.Status.SUBMITTED,
        )
        self.return_item = ReturnRequestItem.objects.create(
            return_request=self.return_req,
            order_item=self.order_item,
            quantity=1,
        )

        self.admin_url = reverse("admin-return-update", kwargs={"reference": self.return_req.reference})

    def test_only_admin_can_manage_returns(self):
        self.client.force_authenticate(user=self.customer)
        response = self.client.patch(self.admin_url, {"status": "APPROVED"})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_valid_return_approval(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.patch(self.admin_url, {"status": "APPROVED", "admin_note": "Approved"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.return_req.refresh_from_db()
        self.assertEqual(self.return_req.status, ReturnRequest.Status.APPROVED)

    def test_invalid_transition_rejected(self):
        self.client.force_authenticate(user=self.admin)
        # Try to jump straight to COMPLETED without INSPECTED
        response = self.client.patch(self.admin_url, {"status": "COMPLETED"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)