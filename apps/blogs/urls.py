from django.urls import path, include

from rest_framework.routers import DefaultRouter

from apps.blogs.views import CategoryViewSet, TagViewSet, PostViewSet


router = DefaultRouter(trailing_slash=False)
router.register(prefix="categories", viewset=CategoryViewSet, basename="category")
router.register(prefix="tags", viewset=TagViewSet, basename="tag")
router.register(prefix="posts", viewset=PostViewSet, basename="post")


urlpatterns = [
    path("v1/", include(router.urls))
]

