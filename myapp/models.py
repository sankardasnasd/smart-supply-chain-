from django.db import models
from django.contrib.auth.models import User


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    sku = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    cost_price = models.DecimalField(max_digits=10, decimal_places=2)
    selling_price = models.DecimalField(max_digits=10, decimal_places=2)
    holding_cost_per_unit = models.DecimalField(max_digits=8, decimal_places=2, default=1.00)  # NSGA-II cost calculation
    stock_quantity = models.PositiveIntegerField(default=0)
    reorder_threshold = models.PositiveIntegerField(default=10)
    expiry_date = models.DateField(blank=True, null=True)
    is_slow_moving = models.BooleanField(default=False)
    active_discount_percent = models.FloatField(default=0.0)  # Updated by Fuzzy Logic
    created_at = models.DateTimeField(auto_now_add=True)


class Staff_table(models.Model):
    LOGIN = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='staff_profile')
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=15, unique=True)
    qualification = models.CharField(max_length=50)
    age = models.CharField(max_length=15)
    type = models.CharField(max_length=20)
    image = models.FileField(upload_to='staff/', blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    address = models.TextField()
    joined_at = models.DateTimeField(auto_now_add=True)


class Customer(models.Model):
    name = models.CharField(max_length=150)
    LOGIN = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='customer_profile')
    phone = models.CharField(max_length=15, unique=True)
    email = models.EmailField(blank=True, null=True)
    total_spent = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    visit_count = models.PositiveIntegerField(default=0)
    is_loyal = models.BooleanField(default=False)
    joined_at = models.DateTimeField(auto_now_add=True)


class Bill(models.Model):
    bill_number = models.CharField(max_length=50, unique=True)
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True, related_name='bills')
    billed_by = models.ForeignKey(Staff_table, on_delete=models.SET_NULL, null=True)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    final_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    created_at = models.DateTimeField(auto_now_add=True)


class BillItem(models.Model):
    bill = models.ForeignKey(Bill, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='sold_items')
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    applied_discount_percent = models.FloatField(default=0.0)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)


class DemandForecast(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='forecasts')
    forecast_date = models.DateField()
    predicted_demand = models.FloatField()
    model_accuracy_rmse = models.FloatField(blank=True, null=True)
    generated_at = models.DateTimeField(auto_now_add=True)


class InventoryOptimization(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='optimizations')
    current_stock = models.PositiveIntegerField()
    predicted_demand = models.FloatField()
    optimal_reorder_qty = models.PositiveIntegerField()  # Pareto-optimal quantity from NSGA-II
    estimated_holding_cost = models.DecimalField(max_digits=10, decimal_places=2)
    expected_service_level = models.FloatField()  # e.g., 98.5% stock availability
    is_ordered = models.BooleanField(default=False)
    optimized_at = models.DateTimeField(auto_now_add=True)


class FuzzyDecisionLog(models.Model):
    URGENCY_CHOICES = (
        ('Low', 'Low'),
        ('Medium', 'Medium'),
        ('High', 'High'),
        ('Critical', 'Critical'),
    )
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='fuzzy_logs')
    stock_level_input = models.IntegerField()
    sales_velocity_input = models.FloatField()  # Units sold per day
    days_to_expiry_input = models.IntegerField()
    reorder_urgency = models.CharField(max_length=15, choices=URGENCY_CHOICES)
    recommended_discount = models.FloatField()  # Output from Fuzzy Inference System (%)
    is_applied = models.BooleanField(default=False)
    evaluated_at = models.DateTimeField(auto_now_add=True)


class ComboRecommendation(models.Model):
    product_a = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='combo_primary')
    product_b = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='combo_secondary')
    support = models.FloatField()
    confidence = models.FloatField()
    lift = models.FloatField()
    combo_discount_percent = models.FloatField(default=5.0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)