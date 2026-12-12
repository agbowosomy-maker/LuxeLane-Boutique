from django.urls import path

from .views import (
    AdminInventorySummaryView,
    AdminLowStockView,
    AdminStockUpdateView,
    AdminProductCSVPreviewView,
    AdminProductCSVImportView,  # <-- NEW IMPORT
    AdminCatalogueSourcesView,
    AdminCatalogueConfigView,
)

urlpatterns = [
    # Inventory
    path("summary/", AdminInventorySummaryView.as_view(), name="admin-inventory-summary"),
    path("low-stock/", AdminLowStockView.as_view(), name="admin-low-stock"),
    path("variants/<int:variant_id>/stock/", AdminStockUpdateView.as_view(), name="admin-stock-update"),

    # CSV Import
    path("products/csv-preview/", AdminProductCSVPreviewView.as_view(), name="admin-product-csv-preview"),
    path("products/csv-import/", AdminProductCSVImportView.as_view(), name="admin-product-csv-import"), # <-- NEW ROUTE

    # System Sources & Config
    path("catalogue-sources/", AdminCatalogueSourcesView.as_view(), name="admin-catalogue-sources"),
    path("catalogue-config/", AdminCatalogueConfigView.as_view(), name="admin-catalogue-config"),
]