
from decimal import Decimal, InvalidOperation

import requests

from django.db import transaction
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import OrderReport, ProductReport
from .serializers import OrderReportSerializer, ProductReportSerializer


AUTH_SERVICE_URL = "http://127.0.0.1:8000/auth/"
PRODUCT_SERVICE_URL = "http://127.0.0.1:8001/products/"
ORDER_SERVICE_URL = "http://127.0.0.1:8002/orders/"

TIMEOUT = 5
MONEY = Decimal("0.01")


# ==========================================
# 1. XAC THUC QUA AUTH SERVICE
# ==========================================

def check_auth(request):
    token = request.headers.get("Authorization", "")

    if not token.startswith("Bearer "):
        return False

    try:
        response = requests.post(
            AUTH_SERVICE_URL,
            headers={"Authorization": token},
            timeout=TIMEOUT
        )
        return response.status_code == 200

    except requests.RequestException:
        return False


def unauthorized():
    return Response(
        {"message": "Token khong hop le hoac Auth Service khong kha dung"},
        status=status.HTTP_401_UNAUTHORIZED
    )


# ==========================================
# 2. GOI API CAC SERVICE KHAC
# ==========================================

def get_service_data(url, request):
    try:
        response = requests.get(
            url,
            headers={
                "Authorization": request.headers.get(
                    "Authorization", ""
                )
            },
            timeout=TIMEOUT
        )

        if response.status_code != 200:
            return None

        return response.json()

    except (requests.RequestException, ValueError):
        return None


def get_order(order_id, request):
    return get_service_data(
        f"{ORDER_SERVICE_URL}{order_id}/",
        request
    )


def get_product(product_id, request):
    return get_service_data(
        f"{PRODUCT_SERVICE_URL}{product_id}/",
        request
    )


# ==========================================
# 3. CAC HAM TINH TOAN
# ==========================================

def parse_money(value):
    try:
        result = Decimal(str(value))

        if not result.is_finite() or result < 0:
            return None

        return result.quantize(MONEY)

    except (InvalidOperation, ValueError, TypeError):
        return None


def calculate_product(item, unit_cost):
    quantity = int(item["quantity"])

    unit_price = Decimal(str(item["unit_price"]))

    revenue = (unit_price * quantity).quantize(MONEY)
    cost = (unit_cost * quantity).quantize(MONEY)
    profit = revenue - cost

    return {
        "product_id": int(item["product_id"]),
        "total_sold": quantity,
        "revenue": revenue,
        "cost": cost,
        "profit": profit
    }


def update_order_report(order_report):
    product_reports = order_report.product_reports.all()

    revenue = sum(
        (p.revenue for p in product_reports),
        Decimal("0.00")
    )

    cost = sum(
        (p.cost for p in product_reports),
        Decimal("0.00")
    )

    order_report.total_revenue = revenue
    order_report.total_cost = cost
    order_report.total_profit = revenue - cost

    order_report.save(
        using="reports",
        update_fields=[
            "total_revenue",
            "total_cost",
            "total_profit"
        ]
    )


# ==========================================
# 4. BAO CAO SAN PHAM - GET / POST
# ==========================================

@api_view(["GET", "POST"])
def product_report_list_create(request):

    if not check_auth(request):
        return unauthorized()

    if request.method == "GET":
        reports = ProductReport.objects.using(
            "reports"
        ).all().order_by("id")

        serializer = ProductReportSerializer(
            reports,
            many=True
        )

        return Response(serializer.data)

    # POST: Tao bao cao san pham

    order_report_id = request.data.get("order_report")
    product_id = request.data.get("product_id")
    unit_cost = parse_money(request.data.get("unit_cost"))

    try:
        order_report_id = int(order_report_id)
        product_id = int(product_id)

        if order_report_id <= 0 or product_id <= 0:
            raise ValueError()

    except (TypeError, ValueError):
        return Response(
            {"message": "order_report va product_id phai la so nguyen duong"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if unit_cost is None:
        return Response(
            {"message": "unit_cost phai la so khong am"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        order_report = OrderReport.objects.using(
            "reports"
        ).get(id=order_report_id)

    except OrderReport.DoesNotExist:
        return Response(
            {"message": "Khong tim thay bao cao don hang"},
            status=status.HTTP_404_NOT_FOUND
        )

    if ProductReport.objects.using("reports").filter(
        order_report_id=order_report_id,
        product_id=product_id
    ).exists():
        return Response(
            {"message": "San pham da co trong bao cao don hang"},
            status=status.HTTP_400_BAD_REQUEST
        )

    order = get_order(order_report.order_id, request)
    product = get_product(product_id, request)

    if order is None or product is None:
        return Response(
            {"message": "Khong lay duoc du lieu tu Order/Product Service"},
            status=status.HTTP_502_BAD_GATEWAY
        )

    if order.get("status") != "completed":
        return Response(
            {"message": "Chi bao cao don hang da completed"},
            status=status.HTTP_400_BAD_REQUEST
        )

    items = order.get("items", [])

    matching_items = [
        item for item in items
        if str(item.get("product_id")) == str(product_id)
    ]

    if not matching_items:
        return Response(
            {"message": "San pham khong thuoc don hang"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        total_sold = sum(
            int(item["quantity"]) for item in matching_items
        )

        revenue = sum(
            (
                Decimal(str(item["unit_price"]))
                * int(item["quantity"])
                for item in matching_items
            ),
            Decimal("0.00")
        ).quantize(MONEY)

        if total_sold <= 0:
            raise ValueError()

        cost = (unit_cost * total_sold).quantize(MONEY)

    except (KeyError, TypeError, ValueError, InvalidOperation):
        return Response(
            {"message": "Du lieu san pham trong don hang khong hop le"},
            status=status.HTTP_400_BAD_REQUEST
        )

    with transaction.atomic(using="reports"):
        report = ProductReport.objects.using("reports").create(
            order_report=order_report,
            product_id=product_id,
            total_sold=total_sold,
            revenue=revenue,
            cost=cost,
            profit=revenue - cost
        )

        update_order_report(order_report)

    return Response(
        ProductReportSerializer(report).data,
        status=status.HTTP_201_CREATED
    )


# ==========================================
# 5. CHI TIET / XOA BAO CAO SAN PHAM
# ==========================================

@api_view(["GET", "DELETE"])
def product_report_detail(request, pk):

    if not check_auth(request):
        return unauthorized()

    try:
        report = ProductReport.objects.using(
            "reports"
        ).get(pk=pk)

    except ProductReport.DoesNotExist:
        return Response(
            {"message": "Khong tim thay bao cao san pham"},
            status=status.HTTP_404_NOT_FOUND
        )

    if request.method == "GET":
        return Response(
            ProductReportSerializer(report).data
        )

    with transaction.atomic(using="reports"):
        order_report = report.order_report

        report.delete(using="reports")

        update_order_report(order_report)

    return Response(
        {"message": "Xoa bao cao san pham thanh cong"},
        status=status.HTTP_200_OK
    )


# ==========================================
# 6. BAO CAO DON HANG - GET / POST
# ==========================================

@api_view(["GET", "POST"])
def order_report_list_create(request):

    if not check_auth(request):
        return unauthorized()

    if request.method == "GET":
        reports = OrderReport.objects.using(
            "reports"
        ).all().order_by("id")

        serializer = OrderReportSerializer(
            reports,
            many=True
        )

        return Response(serializer.data)

    # POST: Tao bao cao don hang

    try:
        order_id = int(request.data.get("order_id"))

        if order_id <= 0:
            raise ValueError()

    except (TypeError, ValueError):
        return Response(
            {"message": "order_id phai la so nguyen duong"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if OrderReport.objects.using("reports").filter(
        order_id=order_id
    ).exists():
        return Response(
            {"message": "Don hang da co bao cao"},
            status=status.HTTP_400_BAD_REQUEST
        )

    order = get_order(order_id, request)

    if order is None:
        return Response(
            {"message": "Khong lay duoc don hang tu Order Service"},
            status=status.HTTP_502_BAD_GATEWAY
        )

    if order.get("status") != "completed":
        return Response(
            {"message": "Chi tao bao cao cho don hang completed"},
            status=status.HTTP_400_BAD_REQUEST
        )

    items = order.get("items", [])
    unit_costs = request.data.get("unit_costs", {})

    if not isinstance(items, list) or not items:
        return Response(
            {"message": "Don hang khong co san pham"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if not isinstance(unit_costs, dict):
        return Response(
            {"message": "unit_costs phai la object"},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Gom cac dong theo product_id
    grouped = {}

    try:
        for item in items:
            product_id = int(item["product_id"])
            quantity = int(item["quantity"])

            if product_id <= 0 or quantity <= 0:
                raise ValueError()

            product = get_product(product_id, request)

            if product is None:
                return Response(
                    {"message": f"Khong lay duoc san pham {product_id}"},
                    status=status.HTTP_502_BAD_GATEWAY
                )

            unit_cost = parse_money(
                unit_costs.get(str(product_id))
            )

            if unit_cost is None:
                return Response(
                    {"message": f"Thieu gia nhap cua san pham {product_id}"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            data = calculate_product(item, unit_cost)

            if product_id not in grouped:
                grouped[product_id] = {
                    "total_sold": 0,
                    "revenue": Decimal("0.00"),
                    "cost": Decimal("0.00")
                }

            grouped[product_id]["total_sold"] += data["total_sold"]
            grouped[product_id]["revenue"] += data["revenue"]
            grouped[product_id]["cost"] += data["cost"]

    except (KeyError, TypeError, ValueError, InvalidOperation):
        return Response(
            {"message": "Du lieu chi tiet don hang khong hop le"},
            status=status.HTTP_400_BAD_REQUEST
        )

    total_revenue = sum(
        (v["revenue"] for v in grouped.values()),
        Decimal("0.00")
    )

    total_cost = sum(
        (v["cost"] for v in grouped.values()),
        Decimal("0.00")
    )

    with transaction.atomic(using="reports"):
        order_report = OrderReport.objects.using(
            "reports"
        ).create(
            order_id=order_id,
            total_revenue=total_revenue,
            total_cost=total_cost,
            total_profit=total_revenue - total_cost
        )

        for product_id, data in grouped.items():
            ProductReport.objects.using("reports").create(
                order_report=order_report,
                product_id=product_id,
                total_sold=data["total_sold"],
                revenue=data["revenue"],
                cost=data["cost"],
                profit=data["revenue"] - data["cost"]
            )

    order_report.refresh_from_db(using="reports")

    return Response(
        OrderReportSerializer(order_report).data,
        status=status.HTTP_201_CREATED
    )


# ==========================================
# 7. CHI TIET / XOA BAO CAO DON HANG
# ==========================================

@api_view(["GET", "DELETE"])
def order_report_detail(request, pk):

    if not check_auth(request):
        return unauthorized()

    try:
        report = OrderReport.objects.using(
            "reports"
        ).get(pk=pk)

    except OrderReport.DoesNotExist:
        return Response(
            {"message": "Khong tim thay bao cao don hang"},
            status=status.HTTP_404_NOT_FOUND
        )

    if request.method == "GET":
        return Response(
            OrderReportSerializer(report).data
        )

    report.delete(using="reports")

    return Response(
        {"message": "Xoa bao cao don hang thanh cong"},
        status=status.HTTP_200_OK
    )
