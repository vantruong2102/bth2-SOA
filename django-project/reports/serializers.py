
from rest_framework import serializers
from .models import OrderReport, ProductReport


class ProductReportSerializer(serializers.ModelSerializer):

    class Meta:
        model = ProductReport

        fields = [
            'id',
            'order_report',
            'product_id',
            'total_sold',
            'revenue',
            'cost',
            'profit'
        ]

        read_only_fields = [
            'id',
            'revenue',
            'cost',
            'profit'
        ]

    def validate_total_sold(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "So luong san pham da ban phai lon hon 0"
            )
        return value


class OrderReportSerializer(serializers.ModelSerializer):

    product_reports = ProductReportSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = OrderReport

        fields = [
            'id',
            'order_id',
            'total_revenue',
            'total_cost',
            'total_profit',
            'product_reports'
        ]

        read_only_fields = [
            'id',
            'total_revenue',
            'total_cost',
            'total_profit',
            'product_reports'
        ]

    def validate_order_id(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "ID don hang phai lon hon 0"
            )
        return value
