from typing import Any
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

# from django.contrib.auth.models import update_last_login

from rest_framework.viewsets import ViewSet
from rest_framework.decorators import action
from rest_framework.request import Request as DRFRequest
from rest_framework.response import Response as DRFResponse
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.status import HTTP_200_OK, HTTP_201_CREATED, HTTP_400_BAD_REQUEST

from apps.abstracts.mixins import DRFResponseMixin
from apps.abstracts.decorators import validate_serializer_data
from apps.auths.serializers.users import (
    UserRegisterSerializer,
    UserLoginSerializer,
    UserDetailSerializer,
    UserUpdateSerializer,
)
from apps.auths.permissions import IsUserOwner
from apps.auths.models import User


ACCESS_TOKEN_HEADER: str = "X-Access-Token"
REFRESH_TOKEN_HEADER: str = "X-Refresh-Token"


class UserViewSet(DRFResponseMixin, ViewSet):
    """User ViewSet for handling user-related actions"""

    queryset = User.objects
    # serializer_class = UserBaseSerializer  # fallback?

    @action(
        methods=("POST",),
        detail=False,
        url_path="login",
        url_name="login",
        permission_classes=(AllowAny,),
    )
    @validate_serializer_data(serializer_class=UserLoginSerializer)
    def login(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        """Handle user login"""

        serializer: UserLoginSerializer = kwargs["serializer"]
        user: User = serializer.validated_data.pop("user")

        # update_last_login(None, user)
        # additional query, could add in login serializer

        refresh_token: RefreshToken = RefreshToken.for_user(user)
        access_token: str = str(refresh_token.access_token)

        headers = {
            ACCESS_TOKEN_HEADER: access_token,
            REFRESH_TOKEN_HEADER: str(refresh_token),
        }

        return DRFResponse(
            data=UserDetailSerializer(user).data,
            status=HTTP_200_OK,
            headers=headers,
        )

    @action(
        methods=("POST",),
        detail=False,
        url_path="register",
        url_name="register",
        permission_classes=(AllowAny,),
    )
    @validate_serializer_data(serializer_class=UserRegisterSerializer)
    def register(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        """Handle user register"""

        serializer: UserRegisterSerializer = kwargs["serializer"]
        user = serializer.save()
        return self.get_drf_response(
            request=request,
            data=user,
            serializer_class=UserDetailSerializer,
            status_code=HTTP_201_CREATED
        )

    @action(
        methods=("GET", "PATCH"),
        detail=False,
        url_path="me",
        url_name="me",
        permission_classes=(IsAuthenticated, IsUserOwner,),
    )
    def me(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        """Handle me"""

        if request.method == "GET":
            return self.get_drf_response(
                request=request,
                data=request.user,
                serializer_class=UserDetailSerializer
            )
        # no way to avoid using is valid if action handles several http methods?
        serializer = UserUpdateSerializer(
            instance=request.user, data=request.data, partial=True
        )

        if serializer.is_valid():
            user = serializer.save()
            return self.get_drf_response(
                request=request,
                data=user,
                serializer_class=UserDetailSerializer
            )
        return DRFResponse(serializer.errors, status=HTTP_400_BAD_REQUEST)

        


class CustomTokenRefreshView(TokenRefreshView):
    """Custom TokenRefreshView"""

    def post(self, request: DRFRequest, *args, **kwargs) -> DRFResponse:
        response = super().post(request, *args, **kwargs)

        headers = {ACCESS_TOKEN_HEADER: response.data["access"]}

        return DRFResponse(status=HTTP_200_OK, headers=headers)
