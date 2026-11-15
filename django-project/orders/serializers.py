
from rest_framework import serializers
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = OrderItem
        fields = [
            'id',
            'order',
            'product_id',
            'product_name',
            'quantity',
            'unit_price',
            'total_price'
        ]

        read_only_fields = ['id', 'total_price']

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "So luong san pham phai lon hon 0"
            )

        return value


class OrderSerializer(serializers.ModelSerializer):

    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            'id',
            'customer_name',
            'customer_email',
            'total_amount',
            'status',
            'created_at',
            'updated_at',
            'items'
        ]

        read_only_fields = [
            'id',
            'total_amount',
            'created_at',
            'updated_at'
        ]

    def validate_status(self, value):
        if value not in ['pending', 'completed', 'cancelled']:
            raise serializers.ValidationError(
                "Trang thai don hang khong hop le"
            )

        return value
