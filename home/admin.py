from django.contrib import admin
from django import forms
from .models import Product, Category



class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'discount', 'available', 'created', 'updated')
    list_filter = ('available', 'category')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}
    raw_id_fields = ('category',)

admin.site.register(Product, ProductAdmin)
admin.site.register(Category)
