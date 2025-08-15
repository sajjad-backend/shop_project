from django.conf import settings
from django.db import models
from home.models import Product 
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class DiscountCode(models.Model):
    code = models.CharField(max_length=50, unique=True)
    discount_percent = models.PositiveIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="درصد تخفیف (بین ۰ تا ۱۰۰)"
    )
    active = models.BooleanField(default=True)
    valid_from = models.DateTimeField()
    valid_to = models.DateTimeField()
    usage_limit = models.PositiveIntegerField(null=True, blank=True, help_text="حداکثر دفعات استفاده (تهی یعنی نامحدود)")
    used_count = models.PositiveIntegerField(default=0)

    def is_valid(self):
        now = timezone.now()
        return (
            self.active and
            self.valid_from <= now <= self.valid_to and
            (self.usage_limit is None or self.used_count < self.usage_limit)
        )

    def __str__(self):
        return self.code
    

class CartItem(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'product']

    def __str__(self):
        return f"{self.user.full_name} - {self.product.name} ({self.quantity})"

    def total_price(self):
        return self.quantity * self.product.final_price


class Order(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    is_paid = models.BooleanField(default=False)
    paid_at = models.DateTimeField(null=True, blank=True)
    tracking_code = models.CharField(max_length=50, blank=True, null=True)
    discount_code = models.ForeignKey(DiscountCode, null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return f"Order #{self.id} - {self.user.full_name}"

    def total_price_before_discount(self):
        return sum(item.total_price() for item in self.items.all())

    def total_price_after_discount(self):
        total = self.total_price_before_discount()
        if self.discount_code:
            total *= (100 - self.discount_code.discount_percent) / 100
        return int(total)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    price_at_time = models.IntegerField()  # ذخیره قیمت لحظه سفارش

    def total_price(self):
        quantity = self.quantity if self.quantity is not None else 0
        price = self.price_at_time if self.price_at_time is not None else 0
        return quantity * price

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"


