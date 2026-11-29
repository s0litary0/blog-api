from typing import Any

from django.db.models import Count, Q, Prefetch
from django.core.cache import cache

from rest_framework.viewsets import ViewSet
from rest_framework.decorators import action
from rest_framework.request import Request as DRFRequest
from rest_framework.response import Response as DRFResponse
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.status import (
    HTTP_200_OK,
    HTTP_201_CREATED,
    HTTP_204_NO_CONTENT,
    HTTP_400_BAD_REQUEST,
    HTTP_404_NOT_FOUND,
)

from apps.abstracts.mixins import DRFResponseMixin
from apps.abstracts.decorators import (
    validate_serializer_data,
    find_queryset_object_by_query_pk,
)
from apps.blogs.serializers.categories import CategoryListSerializer
from apps.blogs.serializers.tags import TagListSerializer
from apps.blogs.serializers.posts import (
    PostListSerializer,
    PostListFiltersSerializer,
    PostDetailSerializer,
    PostCreateSerializer,
    PostUpdateSerializer,
)
from apps.blogs.serializers.comments import (
    CommentListSerializer,
    CommentCreateSerializer,
    CommentDetailSerializer,
)
from apps.blogs.models import Category, Tag, Post, Comment
from apps.blogs.paginators import PostPagination
from apps.blogs.permissions import IsPostOwner, IsPostOwnerOrStaff
from apps.blogs.tasks import send_new_comment_email


CATEGORIES_CACHE_KEY = "categories:list"
CATEGORIES_CACHE_TIMEOUT = 60 * 10  # 10 minutes

TAGS_CACHE_KEY = "tags:list"
TAGS_CACHE_TIMEOUT = 60 * 10  # 10 minutes


class CategoryViewSet(DRFResponseMixin, ViewSet):
    """Categories ViewSet for handling category-related actions"""

    queryset = Category.objects

    def list(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        """List all categories"""

        data = cache.get(CATEGORIES_CACHE_KEY)

        if data is None:
            categories = self.queryset.all().order_by("name")
            data = CategoryListSerializer(categories, many=True).data
            cache.set(CATEGORIES_CACHE_KEY, data, CATEGORIES_CACHE_TIMEOUT)
            
        return DRFResponse(data=data, status=HTTP_200_OK)

    
class TagViewSet(DRFResponseMixin, ViewSet):
    """Tags ViewSet for handling category-related actions"""

    queryset = Tag.objects

    def list(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        """List all tags"""

        data = cache.get(TAGS_CACHE_KEY)

        if data is None:
            tags = self.queryset.all().order_by("name")
            data = TagListSerializer(tags, many=True).data
            cache.set(TAGS_CACHE_KEY, data, TAGS_CACHE_TIMEOUT)
            
        return DRFResponse(data=data, status=HTTP_200_OK)


class PostViewSet(DRFResponseMixin, ViewSet):
    """Post ViewSet for handling post-related actions"""

    queryset = Post.objects
    pagination_class = PostPagination

    def get_permissions(self):
        """Permissions for standard actions"""

        if self.action in ["list", "retrieve"]:
            permission_classes = [AllowAny]
        elif self.action in ["partial_update"]:
            permission_classes = [IsAuthenticated, IsPostOwner]
        elif self.action in ["destroy"]:
            permission_classes = [IsAuthenticated, IsPostOwnerOrStaff]
        elif self.action in ["comments"]:
            if self.request.method == "POST":
                permission_classes = [IsAuthenticated]
            else:
                permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated]

        return [permission() for permission in permission_classes]

    @validate_serializer_data(serializer_class=PostListFiltersSerializer)
    def list(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        """List all published posts, newest first, 10 per page. ?category=<slug>: only this category"""

        published_posts = (
            self.queryset.select_related("author", "category")
            .prefetch_related("tags", "comments")
            .filter(status=Post.Statuses.PUBLISHED)
            .annotate(comments_count=Count("comments"))
            .order_by("-created_at")
        )

        query_params: dict[str, Any] = kwargs["validated_data"]
        filters: Q = Q()

        category = query_params["category"]
        if category:
            filters &= Q(category__name=category)

        filtered_posts = published_posts.filter(filters)

        return self.get_drf_response(
            request=request,
            data=filtered_posts,
            serializer_class=PostListSerializer,
            many=True,
            paginator=self.pagination_class(),
            status_code=HTTP_200_OK,
        )

    @find_queryset_object_by_query_pk(queryset=queryset, entity_name="Post")
    def retrieve(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        """Retrive published post or draft post for author by id"""

        post: Post = kwargs["object"]

        if post.status == Post.Statuses.DRAFT:
            if post.author != request.user:
                return DRFResponse(status=HTTP_404_NOT_FOUND)

        return self.get_drf_response(
            request=request,
            data=post,
            serializer_class=PostDetailSerializer,
            status_code=HTTP_200_OK,
        )

    @validate_serializer_data(serializer_class=PostCreateSerializer)
    def create(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        """Create a new post instance"""

        serializer: PostCreateSerializer = kwargs["serializer"]
        # validated_data: dict[str, Any] = kwargs["validated_data"]

        new_post: Post = serializer.save(author=request.user)

        return self.get_drf_response(
            request=request,
            data=new_post,
            serializer_class=PostDetailSerializer,
            status_code=HTTP_201_CREATED,
        )

    @find_queryset_object_by_query_pk(queryset=queryset, entity_name="Post")
    @validate_serializer_data(serializer_class=PostUpdateSerializer)
    def partial_update(
        self, request: DRFRequest, *args: Any, **kwargs: Any
    ) -> DRFResponse:
        """Partialy update a post by it's id"""

        found_post: Post = kwargs["object"]
        self.check_object_permissions(request=request, obj=found_post)
        serializer: PostUpdateSerializer = kwargs["serializer"]
        serializer.save()

        return DRFResponse(serializer.data, status=HTTP_200_OK)

    @find_queryset_object_by_query_pk(queryset=queryset, entity_name="Post")
    def destroy(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        """Delete a post by it's id"""

        found_post: Post = kwargs["object"]
        self.check_object_permissions(request=request, obj=found_post)
        found_post.delete()

        return DRFResponse(status=HTTP_204_NO_CONTENT)

    @action(
        methods=(
            "GET",
            "POST",
        ),
        detail=True,
        url_path="comments",
        url_name="comments",
    )
    def comments(
        self, request: DRFRequest, pk: int, *args: Any, **kwargs: Any
    ) -> DRFResponse:
        """Handle post comments-related requests"""

        found_post: Post = self.queryset.prefetch_related(
            Prefetch(
                lookup="comments",
                queryset=Comment.objects.select_related("author").order_by(
                    "created_at"
                ),  
            )
        ).get(pk=pk)
        post_comments = found_post.comments.all()
        # could be optimized to not fetch all comments for draft posts

        if found_post.status == Post.Statuses.DRAFT:
            return DRFResponse(status=HTTP_404_NOT_FOUND)

        if request.method == "GET":
            return self.get_drf_response(
                request=request,
                data=post_comments,
                serializer_class=CommentListSerializer,
                many=True,
                status_code=HTTP_200_OK,
            )

        post_serializer = CommentCreateSerializer(data=request.data)
        if post_serializer.is_valid():
            new_comment = post_serializer.save(author=request.user, post=found_post)

            if found_post.author != request.user:
                send_new_comment_email.delay(comment_id=new_comment.id) # type: ignore

            return self.get_drf_response(
                request=request,
                data=new_comment,
                serializer_class=CommentDetailSerializer,
                status_code=HTTP_201_CREATED,
            )
        return DRFResponse(data=post_serializer.errors, status=HTTP_400_BAD_REQUEST)
