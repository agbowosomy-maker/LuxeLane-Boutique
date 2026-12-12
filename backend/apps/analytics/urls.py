from django.urls import path

from .views import (
    AdminAnalyticsOverviewView,
    AdminSalesTrendView,
    AdminProductBreakdownView,
)


urlpatterns = [
    path(
        "overview/",
        AdminAnalyticsOverviewView.as_view(),
        name="analytics-overview",
    ),
    path(
        "sales-trend/",
        AdminSalesTrendView.as_view(),
        name="analytics-sales-trend",
    ),
    path(
        "product-breakdown/",
        AdminProductBreakdownView.as_view(),
        name="analytics-product-breakdown",
    ),
]