from rest_framework.serializers import ModelSerializer

from apps.blogs.models import Tag


class TagBaseSerializer(ModelSerializer):
    """Base Serializer for Tag model"""
    
    class Meta:
        """Meta data of the Serializer"""

        model = Tag
        fields = "__all__"


class TagListSerializer(TagBaseSerializer):
    """Serializer for listing tags"""

    class Meta(TagBaseSerializer.Meta):
        """Meta data of the Serializer."""

        fields = [
            "id",
            "name",
            "slug"
        ]