
from django.urls import path
from . import views


urlpatterns = [
    # Orders
    path('orders/', views.order_list_create),
    path('orders/<int:pk>/', views.order_detail),

    # Order Items
    path('order_items/', views.order_item_list_create),
    path('order_items/<int:pk>/', views.order_item_detail),
]
