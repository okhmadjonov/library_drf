from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status, viewsets
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAdminUser, IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from .filters import BookFilter
from .models import Author, Book
from .serializers import AuthorSerializer, BookSerializer


class LibraryModelViewSet(viewsets.ModelViewSet):
    def get_permissions(self):
        if self.action == "destroy":
            return [IsAdminUser()]
        return [IsAuthenticatedOrReadOnly()]


class AuthorViewSet(LibraryModelViewSet):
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


class BookViewSet(LibraryModelViewSet):
    queryset = Book.objects.select_related("author")
    serializer_class = BookSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = BookFilter
    search_fields = ["title", "isbn", "author__name"]
    ordering_fields = ["title", "published_year", "pages", "created_at"]