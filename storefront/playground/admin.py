from django.contrib import admin
from .models import Category, Product, Customer, Order, OrderItem

# Register your models here.

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    search_fields = ['name']

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'stock', 'available', 'category', 'created_at']
    list_filter = ['available', 'category', 'created_at']
    search_fields = ['name', 'description']
    list_editable = ['price', 'stock', 'available']

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'phone', 'joined_at']
    search_fields = ['name', 'email', 'phone']

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer', 'status', 'total_amount', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['customer__name', 'customer__email']
    inlines = [OrderItemInline]
    
    def save_model(self, request, obj, form, change):
        # Calculate total amount when saving
        super().save_model(request, obj, form, change)
        total = sum(item.price * item.quantity for item in obj.items.all())
        obj.total_amount = total
        obj.save()