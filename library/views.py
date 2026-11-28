from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status, viewsets
from rest_framework.response import Response

from .filters import BookFilter
from .models import Author, Book
from .serializers import AuthorSerializer, BookSerializer


class AuthorViewSet(viewsets.ModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name"]
    ordering_fields = ["name", "birth_year", "created_at"]

    def destroy(self, request, *args, **kwargs):
        author = self.get_object()
        if author.books.exists():
            return Response(
                {"detail": "This author has books and cannot be deleted."},
                status=status.HTTP_409_CONFLICT,
            )
        self.perform_destroy(author)
        return Response(status=status.HTTP_204_NO_CONTENT)


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.select_related("author")
    serializer_class = BookSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = BookFilter
    search_fields = ["title", "isbn", "author__name"]
    ordering_fields = ["title", "published_year", "pages", "created_at"]