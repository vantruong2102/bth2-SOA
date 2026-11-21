
from django.db import models


class OrderReport(models.Model):
    order_id = models.IntegerField()

    total_revenue = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    total_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    total_profit = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    class Meta:
        db_table = 'orders_reports'

    def __str__(self):
        return f"Order Report {self.id} - Order {self.order_id}"


class ProductReport(models.Model):
    order_report = models.ForeignKey(
        OrderReport,
        on_delete=models.CASCADE,
        related_name='product_reports'
    )

    product_id = models.IntegerField()

    total_sold = models.IntegerField(default=0)

    revenue = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    profit = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    class Meta:
        db_table = 'product_reports'

    def __str__(self):
        return f"Product Report {self.id} - Product {self.product_id}"
