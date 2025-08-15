from rest_framework import serializers
from .models import Product, CartItem, OrderItem, Order, DiscountCode
from django.utils import timezone


class ProductMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'name', 'final_price', 'image']


class CartItemSerializer(serializers.ModelSerializer):
    product = ProductMiniSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(),
        write_only=True,
        source='product'
    )

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_id', 'quantity']

    def create(self, validated_data):
        user = validated_data['user']
        product = validated_data['product']
        quantity = validated_data['quantity']

        cart_item, created = CartItem.objects.get_or_create(user=user, product=product)
        if not created:
            cart_item.quantity += quantity
            cart_item.save()
            return cart_item
        return cart_item


class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductMiniSerializer(read_only=True)

    class Meta:
        model = OrderItem
        fields = ['product', 'price', 'quantity']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'created', 'is_paid', 'total_price', 'items']


class CartSerializer(serializers.Serializer):
    items = CartItemSerializer(many=True)
    total_price = serializers.SerializerMethodField()

    def get_total_price(self, items):
        return sum(item.product.final_price * item.quantity for item in items)


class CheckoutSerializer(serializers.Serializer):
    discount_code = serializers.CharField(required=False, allow_blank=True)

    def validate_discount_code(self, value):
        if not value:
            return None

        try:
            discount = DiscountCode.objects.get(code=value, active=True)
        except DiscountCode.DoesNotExist:
            raise serializers.ValidationError("کد تخفیف معتبر نیست.")

        if discount.valid_from and discount.valid_from > timezone.now():
            raise serializers.ValidationError("کد تخفیف هنوز فعال نشده است.")

        if discount.valid_to and discount.valid_to < timezone.now():
            raise serializers.ValidationError("کد تخفیف منقضی شده است.")

        if discount.usage_limit and discount.used_count >= discount.usage_limit:
            raise serializers.ValidationError("کد تخفیف بیش از حد استفاده شده است.")

        return discount