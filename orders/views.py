from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from rest_framework import status, permissions
from .models import CartItem, Order, OrderItem, DiscountCode 
from .serializers import CartItemSerializer, CheckoutSerializer
from rest_framework import generics
from home.models import Product


class CheckoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        cart_items = CartItem.objects.filter(user=user)

        if not cart_items.exists():
            return Response({"detail": "سبد خرید شما خالی است."}, status=status.HTTP_400_BAD_REQUEST)

        discount_code_obj = serializer.validated_data.get('discount_code')
        discount_percent = discount_code_obj.discount_percent if discount_code_obj else 0

        # ساخت سفارش جدید و ذخیره کد تخفیف
        order = Order.objects.create(user=user, discount_code=discount_code_obj)

        # تبدیل هر آیتم سبد خرید به آیتم سفارش
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price_at_time=item.product.final_price  # قیمت واحد محصول
            )

        # حذف آیتم‌های سبد خرید بعد از ساخت سفارش
        cart_items.delete()

        # اگر کد تخفیف وجود داشت، شمارنده استفاده را افزایش بده
        if discount_code_obj:
            discount_code_obj.used_count += 1
            discount_code_obj.save()

        total = order.total_price()  # مجموع قیمت کل سفارش (جمع همه quantity * price_at_time)
        final_price = total * (100 - discount_percent) // 100  # اعمال تخفیف به صورت درصدی

        return Response({
            "detail": "سفارش با موفقیت ثبت شد.",
            "order_id": order.id,
            "total_price_before_discount": total,
            "discount_percent": discount_percent,
            "total_price_after_discount": final_price
        }, status=status.HTTP_201_CREATED)


class CartView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        cart_items = CartItem.objects.filter(user=request.user)
        serializer = CartItemSerializer(cart_items, many=True)
        total_price = sum(item.total_price() for item in cart_items)
        return Response({
            "items": serializer.data,
            "total_price": total_price
        })

    def post(self, request):
        user = request.user
        product_id = request.data.get('product_id')
        quantity = request.data.get('quantity', 1)

        if not product_id:
            return Response({"detail": "محصول مشخص نشده است."}, status=400)

        try:
            quantity = int(quantity)
            if quantity < 1:
                return Response({"detail": "تعداد باید حداقل 1 باشد."}, status=400)
        except ValueError:
            return Response({"detail": "تعداد نامعتبر است."}, status=400)

        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return Response({"detail": "محصول یافت نشد."}, status=404)

        cart_item, created = CartItem.objects.get_or_create(user=user, product=product)

        if not created:
            cart_item.quantity += quantity
            cart_item.save()
        else:
            cart_item.quantity = quantity
            cart_item.save()

        serializer = CartItemSerializer(cart_item)
        return Response(serializer.data, status=200 if not created else 201)


class CartItemUpdateView(generics.UpdateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CartItemSerializer
    lookup_url_kwarg = 'pk'

    def get_queryset(self):
        return CartItem.objects.filter(user=self.request.user)

    def patch(self, request, *args, **kwargs):
        instance = self.get_object()
        quantity = request.data.get('quantity')

        if quantity is None:
            return Response({"error": "مقدار quantity الزامی است."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            quantity = int(quantity)
        except ValueError:
            return Response({"error": "quantity باید عدد صحیح باشد."}, status=status.HTTP_400_BAD_REQUEST)

        if quantity < 0:
            return Response({"error": "quantity نمی‌تواند منفی باشد."}, status=status.HTTP_400_BAD_REQUEST)

        if quantity == 0:
            instance.delete()
            return Response({"message": "محصول از سبد حذف شد."}, status=status.HTTP_204_NO_CONTENT)

        instance.quantity = quantity
        instance.save()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)


class CartItemDeleteView(generics.DestroyAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CartItemSerializer
    lookup_url_kwarg = 'pk'

    def get_queryset(self):
        return CartItem.objects.filter(user=self.request.user)