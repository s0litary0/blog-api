from rest_framework.serializers import ModelSerializer

from apps.blogs.models import Category


class CategoryBaseSerializer(ModelSerializer):
    """Base Serializer for Category model"""
    
    class Meta:
        """Meta data of the Serializer"""

        model = Category
        fields = "__all__"


class CategoryListSerializer(CategoryBaseSerializer):
    """Serializer for listing categories"""

    class Meta(CategoryBaseSerializer.Meta):

        fields = [
            "id",
            "name",
            "slug"
        ]


class CategoryDetailSerializer(CategoryBaseSerializer):
    """Serializer for displaying Category instance detail"""

    class Meta(CategoryBaseSerializer.Meta):

        fields = [
            "id",
            "name",
            "slug"
        ]