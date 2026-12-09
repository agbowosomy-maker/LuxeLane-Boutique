from django.contrib import admin

from .models import (
    Brand,
    Category,
    Product,
    ProductImage,
    ProductVariant,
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