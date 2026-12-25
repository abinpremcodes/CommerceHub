
from rest_framework import generics, filters
from django_filters.rest_framework import DjangoFilterBackend

from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer
from .permissions import IsAdminOrReadOnly
from rest_framework import parsers


class CategoryListView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]


class ProductListView(generics.ListCreateAPIView):
    queryset = Product.objects.filter(is_active=True)
    serializer_class = ProductSerializer
    permission_classes = [IsAdminOrReadOnly]

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = {
        'category': ['exact'],
        'price': ['exact', 'gte', 'lte'],
    }

    search_fields = ['name', 'description', 'sku']

    ordering_fields = ['name', 'price', 'created_at']
    ordering = ['name']

    parser_classes = [
    parsers.MultiPartParser,
    parsers.FormParser,
    parsers.JSONParser,
]


class ProductDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = ProductSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        user = self.request.user

        if user.is_authenticated and user.role in ["SUPER_ADMIN", "ADMIN"]:
            return Product.objects.all()

        return Product.objects.filter(is_active=True)

    parser_classes = [
        parsers.MultiPartParser,
        parsers.FormParser,
        parsers.JSONParser,
    ]
