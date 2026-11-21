
from django.urls import path
from . import views

urlpatterns = [
    # Bao cao san pham
    path(
        'reports/products/',
        views.product_report_list_create,
        name='product_report_list_create'
    ),

    path(
        'reports/products/<int:pk>/',
        views.product_report_detail,
        name='product_report_detail'
    ),

    # Bao cao don hang
    path(
        'reports/orders/',
        views.order_report_list_create,
        name='order_report_list_create'
    ),

    path(
        'reports/orders/<int:pk>/',
        views.order_report_detail,
        name='order_report_detail'
    ),
]
