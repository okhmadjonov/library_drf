from django.db.models import Q
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAdminUser, IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from .filters import BookFilter
from .models import Author, Book
from .permissions import IsAdminOrReadOnly, IsOwnerOrAdmin
from .serializers import AuthorSerializer, BookSerializer


class AuthorViewSet(viewsets.ModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    permission_classes = [IsAdminOrReadOnly]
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
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = BookFilter
    search_fields = ["title", "isbn", "author__name"]
    ordering_fields = ["title", "published_year", "pages", "created_at"]

    def get_permissions(self):
        if self.action in ("publish", "unpublish"):
            return [IsAdminUser()]
        return [IsAuthenticatedOrReadOnly(), IsOwnerOrAdmin()]

    def get_queryset(self):
        queryset = Book.objects.select_related("author", "owner")
        user = self.request.user

        if user.is_staff:
            return queryset
        if user.is_authenticated:
            return queryset.filter(Q(is_published=True) | Q(owner=user))
        return queryset.filter(is_published=True)

    def perform_create(self, serializer):
        user = self.request.user
        # Admin books go live immediately; everyone else waits for approval
        serializer.save(owner=user, is_published=user.is_staff)

    @extend_schema(request=None)
    @action(detail=True, methods=["post"])
    def publish(self, request, pk=None):
        book = self.get_object()
        book.is_published = True
        book.save(update_fields=["is_published", "updated_at"])
        return Response(self.get_serializer(book).data)

    @extend_schema(request=None)
    @action(detail=True, methods=["post"])
    def unpublish(self, request, pk=None):
        book = self.get_object()
        book.is_published = False
        book.save(update_fields=["is_published", "updated_at"])
        return Response(self.get_serializer(book).data)