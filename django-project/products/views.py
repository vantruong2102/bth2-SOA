
import requests
from decimal import Decimal, InvalidOperation

from django.conf import settings

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import Product



import requests
from django.conf import settings



def check_auth(request):
    token = request.headers.get('Authorization')

    if not token:
        print('Product Service: Thieu token')
        return False

    auth_url = getattr(
        settings,
        'AUTH_SERVICE_URL',
        'http://127.0.0.1:8000/auth/'
    )

    try:
        response = requests.post(
            auth_url,
            headers={'Authorization': token},
            json={},
            timeout=5
        )

        # In ket qua de kiem tra loi
        print('Auth Service status:', response.status_code)
        print('Auth Service response:', response.text)

        return response.status_code == 200

    except requests.RequestException as e:
        print('Loi ket noi Auth Service:', str(e))
        return False



def product_to_dict(product):
    return {
        'id': product.id,
        'name': product.name,
        'description': product.description,
        'price': str(product.price),
        'quantity': product.quantity,
        'created_at': product.created_at,
        'updated_at': product.updated_at
    }


def validate_product(data):
    name = data.get('name')
    price = data.get('price')
    quantity = data.get('quantity')
    description = data.get('description', '')

    if not name or price is None or quantity is None:
        return None, 'Vui long nhap name, price va quantity'

    try:
        price = Decimal(str(price))
        quantity = int(quantity)

        if not price.is_finite() or price < 0 or quantity < 0:
            return None, 'Gia va so luong khong hop le'

    except (InvalidOperation, ValueError, TypeError):
        return None, 'Gia va so luong khong hop le'

    return {
        'name': name,
        'description': description,
        'price': price,
        'quantity': quantity
    }, None


@api_view(['GET', 'POST'])
def product_list(request):
    if not check_auth(request):
        return Response(
            {'message': 'Token khong hop le hoac khong ket noi duoc Auth Service'},
            status=status.HTTP_401_UNAUTHORIZED
        )

    if request.method == 'GET':
        products = Product.objects.all().order_by('id')
        data = []

        for product in products:
            data.append(product_to_dict(product))

        return Response(data, status=status.HTTP_200_OK)

    values, error = validate_product(request.data)

    if error:
        return Response(
            {'message': error},
            status=status.HTTP_400_BAD_REQUEST
        )

    product = Product.objects.create(**values)

    return Response(
        {
            'message': 'Them san pham thanh cong',
            'product': product_to_dict(product)
        },
        status=status.HTTP_201_CREATED
    )


@api_view(['GET', 'PUT', 'DELETE'])
def product_detail(request, id):
    if not check_auth(request):
        return Response(
            {'message': 'Token khong hop le hoac khong ket noi duoc Auth Service'},
            status=status.HTTP_401_UNAUTHORIZED
        )

    try:
        product = Product.objects.get(id=id)

    except Product.DoesNotExist:
        return Response(
            {'message': 'Khong tim thay san pham'},
            status=status.HTTP_404_NOT_FOUND
        )

    if request.method == 'GET':
        return Response(product_to_dict(product))

    if request.method == 'PUT':
        values, error = validate_product(request.data)

        if error:
            return Response(
                {'message': error},
                status=status.HTTP_400_BAD_REQUEST
            )

        product.name = values['name']
        product.description = values['description']
        product.price = values['price']
        product.quantity = values['quantity']
        product.save()

        return Response({
            'message': 'Cap nhat san pham thanh cong',
            'product': product_to_dict(product)
        })

    product.delete()

    return Response(
        {'message': 'Xoa san pham thanh cong'},
        status=status.HTTP_200_OK
    )
