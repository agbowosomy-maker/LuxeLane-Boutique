from django.conf import settings
from django.db import models
from django.db.models import Q


class Brand(models.Model):
    """
    Represents a fashion or beauty brand.
    """

    name = models.CharField(
        max_length=150,
        unique=True
    )

    slug = models.SlugField(
        unique=True
    )

    description = models.TextField(
        blank=True
    )

    logo_url = models.URLField(
        blank=True
    )

    website = models.URLField(
        blank=True
    )

    origin = models.CharField(
        max_length=100,
        blank=True
    )

    is_featured = models.BooleanField(
        default=False
    )

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Category(models.Model):
    """
    Supports parent categories and subcategories.
    """

    name = models.CharField(
        max_length=150
    )

    slug = models.SlugField(
        unique=True
    )

    description = models.TextField(
        blank=True
    )

    image = models.ImageField(
        upload_to="categories/",
        null=True,
        blank=True
    )

    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="children"
    )

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class Product(models.Model):
    """
    Stores the main information about a product.
    """

    class ProductType(models.TextChoices):
        CLOTHING = "CLOTHING", "Clothing"
        FOOTWEAR = "FOOTWEAR", "Footwear"
        BAGS = "BAGS", "Bags"
        ACCESSORIES = "ACCESSORIES", "Accessories"
        BEAUTY = "BEAUTY", "Beauty"

    brand = models.ForeignKey(
        Brand,
        on_delete=models.PROTECT,
        related_name="products"
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products"
    )

    name = models.CharField(
        max_length=255
    )

    slug = models.SlugField(
        unique=True
    )

    description = models.TextField(
        blank=True
    )

    product_type = models.CharField(
        max_length=20,
        choices=ProductType.choices
    )

    sku = models.CharField(
        max_length=100,
        unique=True,
        null=True,
        blank=True
    )

    price = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    compare_at_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True
    )

    model_fit_note = models.CharField(
        max_length=255,
        blank=True
    )

    care_or_ingredients = models.TextField(
        blank=True
    )

    occasion_tag = models.CharField(
        max_length=150,
        blank=True
    )

    external_source = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    external_id = models.CharField(
        max_length=150,
        null=True,
        blank=True
    )

    is_active = models.BooleanField(
        default=True
    )

    is_new_arrival = models.BooleanField(
        default=False
    )

    is_trending = models.BooleanField(
        default=False
    )

    is_featured = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ["-created_at"]

        constraints = [
            models.CheckConstraint(
                condition=Q(price__gte=0),
                name="product_price_nonnegative"
            ),

            models.CheckConstraint(
                condition=(
                    Q(compare_at_price__isnull=True)
                    | Q(compare_at_price__gte=0)
                ),
                name="product_compare_price_nonnegative"
            ),

            models.UniqueConstraint(
                fields=["external_source", "external_id"],
                name="unique_external_product"
            ),
        ]

        indexes = [
            models.Index(
                fields=["category", "is_active"]
            ),

            models.Index(
                fields=["brand", "is_active"]
            ),

            models.Index(
                fields=["is_active", "created_at"]
            ),
        ]

    def __str__(self):
        return self.name


class ProductImage(models.Model):
    """
    Stores uploaded product images and display information.
    """

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="images"
    )

    variant = models.ForeignKey(
        "catalog.ProductVariant",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="images"
    )

    image = models.ImageField(
        upload_to="products/",
        null=True,
        blank=True
    )

    alt_text = models.CharField(
        max_length=255,
        blank=True
    )

    is_primary = models.BooleanField(
        default=False
    )

    sort_order = models.PositiveIntegerField(
        default=0
    )

    class Meta:
        ordering = ["sort_order"]

        constraints = [
            models.UniqueConstraint(
                fields=["product"],
                condition=models.Q(is_primary=True),
                name="one_primary_image_per_product"
            )
        ]

    def __str__(self):
        return f"Image for {self.product.name}"


class ProductVariant(models.Model):
    """
    Represents a particular size, colour or shade
    of a product, with its own stock quantity.
    """

    class VariantType(models.TextChoices):
        SIZE = "SIZE", "Size"
        COLOR = "COLOR", "Colour"
        SHADE = "SHADE", "Makeup shade"
        MATERIAL = "MATERIAL", "Material"
        OTHER = "OTHER", "Other"

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="variants"
    )

    sku = models.CharField(
        max_length=100,
        unique=True
    )

    variant_type = models.CharField(
        max_length=20,
        choices=VariantType.choices,
        default=VariantType.OTHER
    )

    size = models.CharField(
        max_length=50,
        blank=True
    )

    colour = models.CharField(
        max_length=80,
        blank=True
    )

    shade = models.CharField(
        max_length=80,
        blank=True
    )

    color_or_shade_name = models.CharField(
        max_length=100,
        blank=True
    )

    hex_code = models.CharField(
        max_length=7,
        blank=True
    )

    undertone = models.CharField(
        max_length=50,
        blank=True
    )

    price_override = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True
    )

    stock_quantity = models.PositiveIntegerField(
        default=0
    )

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ["id"]

        constraints = [
            models.CheckConstraint(
                condition=Q(stock_quantity__gte=0),
                name="variant_stock_nonnegative"
            ),
        ]

    def __str__(self):
        return f"{self.product.name} - {self.sku}"


class BackInStockAlert(models.Model):
    product = models.ForeignKey(
        "catalog.Product",
        on_delete=models.CASCADE,
        related_name="back_in_stock_alerts",
    )

    variant = models.ForeignKey(
        "catalog.ProductVariant",
        on_delete=models.CASCADE,
        related_name="back_in_stock_alerts",
        null=True,
        blank=True,
    )

    email = models.EmailField()

    is_notified = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["-created_at"]

        indexes = [
            models.Index(
                fields=["product", "variant", "is_notified"]
            ),
        ]

    def __str__(self):
        return f"{self.email} - {self.product.name}"


# ---------------------------------------------------------
# NEW MODEL: INVENTORY ADJUSTMENT
# ---------------------------------------------------------

class InventoryAdjustment(models.Model):
    variant = models.ForeignKey(
        "catalog.ProductVariant",
        on_delete=models.PROTECT,
        related_name="inventory_adjustments",
    )

    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="inventory_adjustments",
    )

    previous_quantity = models.PositiveIntegerField()

    new_quantity = models.PositiveIntegerField()

    reason = models.CharField(
        max_length=255,
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return (
            f"{self.variant_id}: "
            f"{self.previous_quantity} → {self.new_quantity}"
        )