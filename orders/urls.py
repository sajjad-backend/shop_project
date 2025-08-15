from django.urls import path
from .views import CartView, CartItemUpdateView, CartItemDeleteView, CheckoutView

urlpatterns = [
    path('checkout/', CheckoutView.as_view(), name='checkout'),  # اگر دارید
    path('cart/', CartView.as_view(), name='cart'),
    path('cart/<int:pk>/', CartItemDeleteView.as_view(), name='cart-delete'),
    path('cart/update/<int:pk>/', CartItemUpdateView.as_view(), name='cart-update'),
]
