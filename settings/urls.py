from django.contrib import admin
from django.urls import path, include


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auths/", include("apps.auths.urls")),
    path("api/blogs/", include("apps.blogs.urls"))
]
