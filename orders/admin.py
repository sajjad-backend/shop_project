from django.contrib import admin
from .models import Order, OrderItem, CartItem, DiscountCode
from django.utils.html import format_html
from django.utils import timezone

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'quantity', 'price_at_time', 'total_price_display')

    def total_price_display(self, obj):
        return f"{obj.total_price():,}"  # نمایش عدد با کاما
    total_price_display.short_description = "قیمت کل آیتم"


class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'created_at',
        'is_paid',
        'discount_code_display',
        'total_price_before_display',
        'discount_percent_display',
        'total_price_after_display',
    )
    list_filter = ('is_paid', 'created_at')
    search_fields = ('user__phone_number', 'user__full_name')
    inlines = [OrderItemInline]
    readonly_fields = (
        'discount_code',
        'total_price_before_display',
        'discount_percent_display',
        'total_price_after_display',
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('user', 'discount_code').prefetch_related('items').distinct()

    def total_price_before_display(self, obj):
        return f"{obj.total_price_before_discount():,}"
    total_price_before_display.short_description = "قیمت قبل تخفیف"

    def discount_percent_display(self, obj):
        if obj.discount_code:
            return f"{obj.discount_code.discount_percent}%"
        return "-"
    discount_percent_display.short_description = "درصد تخفیف"

    def total_price_after_display(self, obj):
        return f"{obj.total_price_after_discount():,}"
    total_price_after_display.short_description = "قیمت بعد تخفیف"

    def discount_code_display(self, obj):
        if obj.discount_code:
            return f"{obj.discount_code.code} ({obj.discount_code.discount_percent}%)"
        return "-"
    discount_code_display.short_description = "کد تخفیف"


class DiscountCodeAdmin(admin.ModelAdmin):
    list_display = (
        'code',
        'discount_percent',
        'active',
        'valid_from',
        'valid_to',
        'usage_info',
        'is_expired_display',
    )
    list_filter = ('active', 'valid_from', 'valid_to')
    search_fields = ('code',)
    readonly_fields = ('used_count', 'is_expired_display', 'usage_info')

    def is_expired_display(self, obj):
        now = timezone.now()
        if obj.valid_to and obj.valid_to < now:
            return format_html('<span style="color: red;">منقضی‌شده</span>')
        return format_html('<span style="color: green;">معتبر</span>')
    is_expired_display.short_description = "وضعیت انقضا"

    def usage_info(self, obj):
        if obj.usage_limit:
            return f"{obj.used_count} / {obj.usage_limit}"
        return f"{obj.used_count} (نامحدود)"
    usage_info.short_description = "تعداد استفاده"
 

admin.site.register(Order, OrderAdmin)
admin.site.register(DiscountCode , DiscountCodeAdmin)
