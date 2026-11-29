from django.contrib import admin
from .models import Category, Expense

# Register your models here.
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')

@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'amount', 'currency', 'converted_amount_usd', 'category', 'date')
    list_filter = ('currency', 'category', 'date')
    search_fields = ('title', 'user__username')
