from django.contrib import admin

from .models import (
    Brand,
    Category,
    Product,
    ProductImage,
    ProductVariant,
    InventoryAdjustment,
)


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "origin",
        "is_featured",
        "is_active",
    )

    list_filter = (
        "is_featured",
        "is_active",
    )

    search_fields = ("name",)

    prepopulated_fields = {
        "slug": ("name",)
    }


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "parent",
        "is_active",
    )

    list_filter = ("is_active",)

    search_fields = ("name",)

    prepopulated_fields = {
        "slug": ("name",)
    }


class ProductImageInline(admin.TabularInline):

    model = ProductImage

    extra = 1


class ProductVariantInline(admin.TabularInline):

    model = ProductVariant

    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "brand",
        "category",
        "product_type",
        "price",
        "is_active",
        "is_new_arrival",
        "is_trending",
        "is_featured",
    )

    list_filter = (
        "brand",
        "category",
        "product_type",
        "is_active",
        "is_new_arrival",
        "is_trending",
        "is_featured",
    )

    search_fields = (
        "name",
        "sku",
        "brand__name",
        "external_id",
    )

    prepopulated_fields = {
        "slug": ("name",)
    }

    inlines = [
        ProductImageInline,
        ProductVariantInline,
    ]


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):

    list_display = (
        "product",
        "is_primary",
        "sort_order",
    )

    search_fields = (
        "product__name",
    )


@admin.register(ProductVariant)
class ProductVariantAdmin(admin.ModelAdmin):

    list_display = (
        "product",
        "sku",
        "variant_type",
        "stock_quantity",
        "is_active",
    )

    list_filter = (
        "variant_type",
        "is_active",
    )

    search_fields = (
        "sku",
        "product__name",
    )


# ---------------------------------------------------------
# NEW: INVENTORY ADJUSTMENT ADMIN
# ---------------------------------------------------------

@admin.register(InventoryAdjustment)
class InventoryAdjustmentAdmin(admin.ModelAdmin):
    list_display = (
        "variant",
        "previous_quantity",
        "new_quantity",
        "changed_by",
        "created_at",
    )

    list_filter = (
        "created_at",
    )

    search_fields = (
        "variant__product__name",
        "changed_by__email",
        "reason",
    )

    readonly_fields = (
        "variant",
        "changed_by",
        "previous_quantity",
        "new_quantity",
        "reason",
        "created_at",
    )

    def has_add_permission(self, request):
        # Prevent manual creation; adjustments are logged by the system
        return False

    def has_change_permission(self, request, obj=None):
        # Prevent editing historical logs
        return False

    def has_delete_permission(self, request, obj=None):
        # Prevent deleting historical logs
        return False