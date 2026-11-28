from rest_framework.routers import DefaultRouter

from .views import AuthorViewSet, BookViewSet

router = DefaultRouter()
router.register("authors", AuthorViewSet, basename="Author")
router.register("books", BookViewSet, basename="Book")

urlpatterns = router.urls