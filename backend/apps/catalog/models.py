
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
    Stores product image URLs and display information.

    Cloudinary integration will be added in a later phase.
    """

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="images"
    )

    image_url = models.URLField()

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

    def __str__(self):
        return f"Image for {self.product.name}"


class ProductVariant(models.Model):
    """
    Represents a particular size, colour or shade
    of a product, with its own stock quantity.
    """

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="variants"
    )

    sku = models.CharField(
        max_length=100,
        unique=True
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
