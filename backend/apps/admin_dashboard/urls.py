from django.urls import path

from apps.admin_dashboard.views import (
    AdminDashboardOverviewView,
    AdminRecentOrdersView,
    AdminDashboardHealthView,
)


urlpatterns = [
    path(
        "overview/",
        AdminDashboardOverviewView.as_view(),
        name="admin-dashboard-overview"
    ),
    path(
        "recent-orders/",
        AdminRecentOrdersView.as_view(),
        name="admin-dashboard-recent-orders"
    ),
    path(
        "health/",
        AdminDashboardHealthView.as_view(),
        name="admin-dashboard-health"
    ),
]