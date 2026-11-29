from typing import Any

from django.utils.text import slugify

from rest_framework.serializers import (
    ModelSerializer,
    Serializer,
    CharField,
    IntegerField,
)

from apps.abstracts.utils import generate_unique_slug
from apps.auths.serializers.users import UserDetailSerializer
from apps.blogs.serializers.categories import CategoryDetailSerializer
from apps.blogs.serializers.tags import TagListSerializer
from apps.blogs.models import Post


class PostBaseSerializer(ModelSerializer):
    """Base Serializer for Post model"""

    class Meta:
        """Meta data of the Serializer"""

        model = Post
        fields = "__all__"


class PostListSerializer(PostBaseSerializer):
    """Serializer for listing posts"""

    author = UserDetailSerializer(read_only=True)
    category = CategoryDetailSerializer(read_only=True)
    tags = TagListSerializer(many=True, read_only=True)
    comments_count = IntegerField(read_only=True)

    class Meta(PostBaseSerializer.Meta):
        """Meta data of the Serializer"""

        fields = [
            "id",
            "title",
            "slug",
            "author",
            "category",
            "tags",
            "comments_count",
            "created_at",
        ]


class PostListFiltersSerializer(Serializer):
    """Serializer for post list filters"""

    category = CharField(default="")


class PostDetailSerializer(PostBaseSerializer):
    """Serializer for displaying Comment instance detail"""

    author = UserDetailSerializer(read_only=True)
    category = CategoryDetailSerializer(read_only=True)
    tags = TagListSerializer(many=True, read_only=True)

    class Meta(PostBaseSerializer.Meta):
        """Meta data of the Serializer"""

        fields = [
            "id",
            "author",
            "title",
            "slug",
            "body",
            "category",
            "tags",
            "created_at",
            "updated_at",
        ]


class PostCreateSerializer(PostBaseSerializer):
    """Serializer for creating Post instances"""

    class Meta(PostBaseSerializer.Meta):
        """Meta data of the Serializer"""

        fields = ["title", "body", "category", "tags", "status"]

    def create(self, validated_data: dict[str, Any]) -> Post:
        """Create new post instance"""

        title = validated_data["title"]
        validated_data["slug"] = generate_unique_slug(
            title,
            list(
                Post.objects.filter(slug__startswith=slugify(title)).values_list(
                    "slug", flat=True
                )
            ),
        )

        return super().create(validated_data)


class PostUpdateSerializer(PostBaseSerializer):
    """Serializer for updating Post instances"""

    class Meta(PostBaseSerializer.Meta):
        """Meta data of the Serializer"""

        fields = ["title", "body", "category", "tags", "status"]

    def update(self, instance: Post, validated_data: dict[str, Any]) -> Post:
        """Update post instance"""

        # title = validated_data["title"]
        # validated_data["slug"] = generate_unique_slug(
        #     title,
        #     list(
        #         Post.objects.filter(slug__startswith=slugify(title)).values_list(
        #             "slug", flat=True
        #         )
        #     ),
        # )

        # why the slug doesn't change?

        return super().update(instance, validated_data)
