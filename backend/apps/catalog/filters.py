import django_filters

from .models import Product


class ProductFilter(django_filters.FilterSet):

    brand = django_filters.CharFilter(
        field_name="brand__slug",
        lookup_expr="iexact"
    )

    category = django_filters.CharFilter(
        field_name="category__slug",
        lookup_expr="iexact"
    )

    subcategory = django_filters.CharFilter(
        field_name="category__parent__slug",
        lookup_expr="iexact"
    )

    size = django_filters.CharFilter(
        field_name="variants__size",
        lookup_expr="iexact"
    )

    color = django_filters.CharFilter(
        field_name="variants__colour",
        lookup_expr="iexact"
    )

    undertone = django_filters.CharFilter(
        field_name="variants__undertone",
        lookup_expr="iexact"
    )

    occasion = django_filters.CharFilter(
        field_name="occasion_tag",
        lookup_expr="icontains"
    )

    min_price = django_filters.NumberFilter(
        field_name="price",
        lookup_expr="gte"
    )

    max_price = django_filters.NumberFilter(
        field_name="price",
        lookup_expr="lte"
    )

    is_new_arrival = django_filters.BooleanFilter(
        field_name="is_new_arrival"
    )

    is_trending = django_filters.BooleanFilter(
        field_name="is_trending"
    )

    is_featured = django_filters.BooleanFilter(
        field_name="is_featured"
    )

    class Meta:
        model = Product

        fields = [
            "brand",
            "category",
            "subcategory",
            "size",
            "color",
            "undertone",
            "occasion",
            "min_price",
            "max_price",
            "is_new_arrival",
            "is_trending",
            "is_featured",
        ]

    @property
    def qs(self):

        return super().qs.distinct()