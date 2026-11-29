from rest_framework.pagination import PageNumberPagination


class PostPagination(PageNumberPagination):
    """Paginator class for posts"""

    page_size = 10
    max_page_size = 100