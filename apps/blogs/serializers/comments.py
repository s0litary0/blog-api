from rest_framework.serializers import ModelSerializer, ValidationError

from apps.auths.serializers.users import UserDetailSerializer
from apps.blogs.serializers.posts import PostDetailSerializer
from apps.blogs.models import Comment


class CommentBaseSerializer(ModelSerializer):
    """Base Serializer for Comment model"""
    
    class Meta:
        """Meta data of the Serializer"""

        model = Comment
        fields = "__all__"


class CommentListSerializer(CommentBaseSerializer):
    """Serializer for listing Comments"""

    author = UserDetailSerializer(read_only=True)
    # post = PostDetailSerializer(read_only=True)

    class Meta(CommentBaseSerializer.Meta):
        """Meta data of the Serializer."""

        fields = [
            "id",
            # "post",
            "author",
            "body",
            "created_at"
        ]


class CommentCreateSerializer(CommentBaseSerializer):
    """Serializer for listing Comments"""

    class Meta(CommentBaseSerializer.Meta):
        """Meta data of the Serializer."""

        fields = [
            "body"
        ]

    def validate_body(self, value: str) -> str:
        if len(value) == 0:
            raise ValidationError("Body is empty")
        return value


class CommentDetailSerializer(CommentBaseSerializer):
    """Serializer for displaying Comment instance detail"""

    author = UserDetailSerializer(read_only=True)
    # post = PostDetailSerializer(read_only=True)

    class Meta(CommentBaseSerializer.Meta):
        """Meta data of the Serializer."""

        fields = [
            "id",
            "author",
            "post",
            "body",
            "created_at"
        ]
