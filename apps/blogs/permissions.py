from typing import Any

from rest_framework.permissions import BasePermission
from rest_framework.request import Request as DRFRequest
from rest_framework.response import Response as DRFResponse

from apps.auths.models import User
from apps.blogs.models import Post


class IsPostOwner(BasePermission):
    """
    Allow access only for post post author.
    """

    message = "Permission denied! You are not author of this post."

    def has_object_permission(self, request: DRFRequest, view: Any, obj: Post) -> bool:
        """Returns True if user is author of the post"""

        user: User = request.user

        return bool(user and user.is_authenticated and obj.author == user)


class IsPostOwnerOrStaff(BasePermission):
    """
    Allow access only for post post author.
    """

    message = "Permission denied! You are not author of this post or staff."

    def has_object_permission(self, request: DRFRequest, view: Any, obj: Post) -> bool:
        """Returns True if user is author of the post"""

        user: User = request.user

        return bool(
            user and 
            (user.is_staff or (user.is_authenticated and obj.author == user))
        )
