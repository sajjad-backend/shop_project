from django.urls import path
from . import views

app_name = 'home'

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),  
    path('products/', views.ProductListView.as_view(), name='product-list'),
    path('products/category/<slug:category_slug>/', views.CategoryProductListView.as_view(), name='category-product-list'),
    path('products/<slug:slug>/', views.ProductDetailView.as_view(), name='product-detail'),
]
