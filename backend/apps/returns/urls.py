from django.urls import path

from .views import (
    CustomerReturnListView,
    CustomerReturnDetailView,
    CreateReturnRequestView,
    AdminReturnListView,
    AdminReturnUpdateView,
    AdminReturnRestockView,
)

urlpatterns = [
    path(
        "",
        CustomerReturnListView.as_view(),
        name="customer-return-list",
    ),
    path(
        "create/",
        CreateReturnRequestView.as_view(),
        name="create-return",
    ),
    path(
        "<uuid:reference>/",
        CustomerReturnDetailView.as_view(),
        name="customer-return-detail",
    ),
    path(
        "admin/",
        AdminReturnListView.as_view(),
        name="admin-return-list",
    ),
    path(
        "admin/<uuid:reference>/",
        AdminReturnUpdateView.as_view(),
        name="admin-return-update",
    ),
    path(
        "admin/inspections/<int:inspection_id>/restock/",
        AdminReturnRestockView.as_view(),
        name="admin-return-restock",
    ),
]