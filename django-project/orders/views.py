
import requests
from decimal import Decimal

from django.conf import settings
from django.db import transaction
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import Order, OrderItem
from .serializers import OrderSerializer, OrderItemSerializer


# Dia chi cac service
AUTH_SERVICE_URL = "http://127.0.0.1:8000/auth/"
PRODUCT_SERVICE_URL = "http://127.0.0.1:8001/products/"


# 1. Kiem tra JWT thong qua Auth Service
def check_auth(request):

    auth_header = request.headers.get("Authorization")

    if not auth_header:
        return False

    try:
        response = requests.post(
            AUTH_SERVICE_URL,
            headers={
                "Authorization": auth_header
            },
            timeout=5
        )

        return response.status_code == 200

    except requests.RequestException:
        return False


# 2. Lay thong tin san pham tu Product Service
def get_product(product_id, token):

    try:
        response = requests.get(
            PRODUCT_SERVICE_URL + str(product_id) + "/",
            headers={
                "Authorization": token
            },
            timeout=5
        )

        if response.status_code != 200:
            return None

        return response.json()

    except requests.RequestException:
        return None


def set_product_quantity(product, quantity, token):
    try:
        response = requests.put(
            PRODUCT_SERVICE_URL + str(product["id"]) + "/",
            headers={"Authorization": token},
            json={
                "name": product["name"],
                "description": product.get("description", ""),
                "price": product["price"],
                "quantity": quantity,
            },
            timeout=5,
        )
        return response.status_code == 200
    except requests.RequestException:
        return False


# 3. Tinh lai tong tien don hang
def update_order_total(order):

    items = OrderItem.objects.filter(order=order)

    total = Decimal("0.00")

    for item in items:
        total += item.total_price

    order.total_amount = total
    order.save(update_fields=["total_amount"])


# 4. Danh sach va tao don hang
@api_view(["GET", "POST"])
def order_list_create(request):

    if not check_auth(request):
        return Response(
            {"error": "Token khong hop le hoac het han"},
            status=status.HTTP_401_UNAUTHORIZED
        )

    if request.method == "GET":

        orders = Order.objects.all().order_by("-created_at")

        serializer = OrderSerializer(orders, many=True)

        return Response(serializer.data)

    # POST: Tao don hang
    customer_name = request.data.get("customer_name")
    customer_email = request.data.get("customer_email")
    items_data = request.data.get("items")

    if not customer_name or not customer_email:
        return Response(
            {"error": "Vui long nhap ten va email khach hang"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if items_data is None:
        items_data = []
    if not isinstance(items_data, list):
        return Response(
            {"error": "items phai la danh sach"},
            status=status.HTTP_400_BAD_REQUEST
        )

    token = request.headers.get("Authorization")

    prepared_items = []
    total_amount = Decimal("0.00")

    # Kiem tra tung san pham
    for item in items_data:

        if not isinstance(item, dict):
            return Response(
                {"error": "Moi san pham phai la object"},
                status=status.HTTP_400_BAD_REQUEST
            )
        product_id = item.get("product_id")
        quantity = item.get("quantity")

        if product_id is None or quantity is None:
            return Response(
                {"error": "Thieu product_id hoac quantity"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            quantity = int(quantity)
        except (ValueError, TypeError):
            return Response(
                {"error": "So luong san pham khong hop le"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if quantity <= 0:
            return Response(
                {"error": "So luong san pham phai lon hon 0"},
                status=status.HTTP_400_BAD_REQUEST
            )

        product = get_product(product_id, token)

        if product is None:
            return Response(
                {"error": "Khong tim thay san pham hoac Product Service khong hoat dong"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if product.get("quantity", 0) < quantity:
            return Response(
                {"error": "San pham khong du so luong trong kho"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            unit_price = Decimal(str(product["price"]))
        except (KeyError, ValueError, TypeError):
            return Response(
                {"error": "Thong tin gia san pham khong hop le"},
                status=status.HTTP_400_BAD_REQUEST
            )

        item_total = unit_price * quantity

        prepared_items.append({
            "product_id": product_id,
            "product_name": product["name"],
            "quantity": quantity,
            "unit_price": unit_price,
            "total_price": item_total
        })

        total_amount += item_total

    # Luu don hang va cac san pham trong don hang
    try:
        with transaction.atomic(using="orders"):

            order = Order.objects.create(
                customer_name=customer_name,
                customer_email=customer_email,
                total_amount=total_amount,
                status="pending"
            )

            for item in prepared_items:
                OrderItem.objects.create(
                    order=order,
                    **item
                )

    except Exception as e:
        return Response(
            {"error": "Khong the tao don hang: " + str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

    serializer = OrderSerializer(order)

    return Response(
        serializer.data,
        status=status.HTTP_201_CREATED
    )


# 5. Xem, cap nhat va xoa don hang
@api_view(["GET", "PUT", "DELETE"])
def order_detail(request, pk):

    if not check_auth(request):
        return Response(
            {"error": "Token khong hop le hoac het han"},
            status=status.HTTP_401_UNAUTHORIZED
        )

    try:
        order = Order.objects.get(pk=pk)
    except Order.DoesNotExist:
        return Response(
            {"error": "Khong tim thay don hang"},
            status=status.HTTP_404_NOT_FOUND
        )

    if request.method == "GET":

        serializer = OrderSerializer(order)

        return Response(serializer.data)

    elif request.method == "PUT":

        if set(request.data.keys()) != {"status"}:
            return Response(
                {"error": "Chi cho phep cap nhat status"},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = OrderSerializer(
            order,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    elif request.method == "DELETE":

        order.delete()

        return Response(
            {"message": "Da xoa don hang"},
            status=status.HTTP_200_OK
        )


# 6. Danh sach va them san pham vao don hang
@api_view(["GET", "POST"])
def order_item_list_create(request):

    if not check_auth(request):
        return Response(
            {"error": "Token khong hop le hoac het han"},
            status=status.HTTP_401_UNAUTHORIZED
        )

    if request.method == "GET":

        items = OrderItem.objects.all()

        serializer = OrderItemSerializer(items, many=True)

        return Response(serializer.data)

    # POST: Them san pham vao don hang
    order_id = request.data.get("order")
    product_id = request.data.get("product_id")
    quantity = request.data.get("quantity")

    try:
        order = Order.objects.get(pk=order_id)
    except (Order.DoesNotExist, ValueError, TypeError):
        return Response(
            {"error": "Don hang khong ton tai"},
            status=status.HTTP_404_NOT_FOUND
        )

    try:
        quantity = int(quantity)
    except (ValueError, TypeError):
        return Response(
            {"error": "So luong khong hop le"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if quantity <= 0:
        return Response(
            {"error": "So luong phai lon hon 0"},
            status=status.HTTP_400_BAD_REQUEST
        )

    token = request.headers.get("Authorization")
    product = get_product(product_id, token)

    if product is None:
        return Response(
            {"error": "Khong tim thay san pham"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        product_id = int(product_id)
    except (TypeError, ValueError):
        return Response(
            {"error": "product_id khong hop le"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if product.get("quantity", 0) < quantity:
        return Response(
            {"error": "San pham khong du so luong trong kho"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if order.status != "pending":
        return Response(
            {"error": "Chi co the them san pham vao don pending"},
            status=status.HTTP_400_BAD_REQUEST
        )

    unit_price = Decimal(str(product["price"]))
    total_price = unit_price * quantity

    if not set_product_quantity(product, product["quantity"] - quantity, token):
        return Response(
            {"error": "Khong cap nhat duoc ton kho qua Product Service"},
            status=status.HTTP_502_BAD_GATEWAY
        )

    try:
        with transaction.atomic(using="orders"):
            item = OrderItem.objects.create(
                order=order,
                product_id=product_id,
                product_name=product["name"],
                quantity=quantity,
                unit_price=unit_price,
                total_price=total_price
            )
            update_order_total(order)
    except Exception:
        set_product_quantity(product, product["quantity"], token)
        return Response(
            {"error": "Khong the luu san pham vao don hang"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

    serializer = OrderItemSerializer(item)

    return Response(
        serializer.data,
        status=status.HTTP_201_CREATED
    )


# 7. Xem, cap nhat va xoa san pham trong don hang
@api_view(["GET", "PUT", "DELETE"])
def order_item_detail(request, pk):

    if not check_auth(request):
        return Response(
            {"error": "Token khong hop le hoac het han"},
            status=status.HTTP_401_UNAUTHORIZED
        )

    try:
        item = OrderItem.objects.get(pk=pk)
    except OrderItem.DoesNotExist:
        return Response(
            {"error": "Khong tim thay san pham trong don hang"},
            status=status.HTTP_404_NOT_FOUND
        )

    if request.method == "GET":

        serializer = OrderItemSerializer(item)

        return Response(serializer.data)

    elif request.method == "PUT":

        product_id = request.data.get("product_id", item.product_id)
        quantity = request.data.get("quantity", item.quantity)

        try:
            quantity = int(quantity)
        except (ValueError, TypeError):
            return Response(
                {"error": "So luong khong hop le"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if quantity <= 0:
            return Response(
                {"error": "So luong phai lon hon 0"},
                status=status.HTTP_400_BAD_REQUEST
            )

        token = request.headers.get("Authorization")
        product = get_product(product_id, token)

        if product is None:
            return Response(
                {"error": "Khong tim thay san pham"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if product.get("quantity", 0) < quantity:
            return Response(
                {"error": "San pham khong du so luong trong kho"},
                status=status.HTTP_400_BAD_REQUEST
            )

        item.product_id = product_id
        item.product_name = product["name"]
        item.quantity = quantity
        item.unit_price = Decimal(str(product["price"]))
        item.total_price = item.unit_price * quantity

        item.save()

        update_order_total(item.order)

        serializer = OrderItemSerializer(item)

        return Response(serializer.data)

    elif request.method == "DELETE":

        order = item.order

        item.delete()

        update_order_total(order)

        return Response(
            {"message": "Da xoa san pham khoi don hang"},
            status=status.HTTP_200_OK
        )
