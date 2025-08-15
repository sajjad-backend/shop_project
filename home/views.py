from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Product, Category
from .serializers import ProductSerializer

class ProductListView(APIView):
    def get(self, request, format=None):
        products = Product.objects.all()
        serializer = ProductSerializer(products, many=True, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)


class CategoryProductListView(APIView):
    def get(self, request, category_slug, format=None):
        try:
            category = Category.objects.get(slug=category_slug)
        except Category.DoesNotExist:
            return Response({'error': 'Category not found'}, status=status.HTTP_404_NOT_FOUND)

        products = category.products.all()
        serializer = ProductSerializer(products, many=True, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)


class ProductDetailView(APIView):
    def get(self, request, slug, format=None):
        try:
            product = Product.objects.get(slug=slug)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = ProductSerializer(product, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)


class HomeView(APIView):
    """نمایش صفحه اصلی با محصولات دسته‌بندی‌شده برای فرانت راحت‌تر"""
    def get(self, request, format=None):
        categories = Category.objects.filter(is_sub=False)
        data = {}

        for category in categories:
            products = category.products.all()[:10]
            serializer = ProductSerializer(products, many=True, context={'request': request})
            data[category.slug] = {
                "category": category.name,
                "products": serializer.data
            }

        return Response(data, status=status.HTTP_200_OK)
