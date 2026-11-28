import django_filters

from .models import Book


class BookFilter(django_filters.FilterSet):
    year_from = django_filters.NumberFilter(field_name="published_year", lookup_expr="gte")
    year_to = django_filters.NumberFilter(field_name="published_year", lookup_expr="lte")
    pages_from = django_filters.NumberFilter(field_name="pages", lookup_expr="gte")
    pages_to = django_filters.NumberFilter(field_name="pages", lookup_expr="lte")

    class Meta:
        model = Book
        fields = ["author", "is_available", "is_published"]