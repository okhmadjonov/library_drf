from datetime import date

from rest_framework import serializers

from .models import Author, Book

MAX_COVER_SIZE = 2 * 1024 * 1024  # 2 MB


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ["id", "name", "bio", "birth_year", "created_at"]
        read_only_fields = ["id", "created_at"]

    def validate_birth_year(self, value):
        if value is not None and not (1 <= value <= date.today().year):
            raise serializers.ValidationError(
                "Birth year must be between 1 and the current year."
            )
        return value


class BookSerializer(serializers.ModelSerializer):
    author_name = serializers.ReadOnlyField(source="author.name")

    class Meta:
        model = Book
        fields = [
            "id",
            "title",
            "author",
            "author_name",
            "isbn",
            "published_year",
            "pages",
            "is_available",
            "cover",
            "owner",
            "is_published",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "owner",
            "is_published",
            "created_at",
            "updated_at",
        ]

    def validate_isbn(self, value):
        if not (value.isdigit() and len(value) == 13):
            raise serializers.ValidationError("ISBN must consist of exactly 13 digits.")
        return value

    def validate_published_year(self, value):
        if value > date.today().year:
            raise serializers.ValidationError("Published year cannot be in the future.")
        return value

    def validate_pages(self, value):
        if value < 1:
            raise serializers.ValidationError("A book must have at least 1 page.")
        return value

    def validate_cover(self, value):
        if value and value.size > MAX_COVER_SIZE:
            raise serializers.ValidationError("Cover image must be 2 MB or smaller.")
        return value

    def validate(self, attrs):
        author = attrs.get("author", getattr(self.instance, "author", None))
        year = attrs.get("published_year", getattr(self.instance, "published_year", None))

        if author and author.birth_year and year and year < author.birth_year:
            raise serializers.ValidationError(
                {"published_year": "A book cannot be published before its author was born."}
            )
        return attrs