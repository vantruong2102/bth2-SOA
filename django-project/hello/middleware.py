
from django.conf import settings
from django.http import JsonResponse

from rest_framework_simplejwt.tokens import AccessToken
from rest_framework_simplejwt.exceptions import TokenError


class JWTMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        # Product Service se goi Auth Service de xac minh token
        if settings.DJANGO_SERVICE == 'product':
            return self.get_response(request)

        # Khong kiem tra token khi dang nhap
        if request.path == '/':
            return self.get_response(request)

        # Khong kiem tra token cho trang admin
        if request.path.startswith('/admin/'):
            return self.get_response(request)

        auth_header = request.headers.get('Authorization')

        if not auth_header:
            return JsonResponse(
                {'message': 'Thieu Authorization Token'},
                status=401
            )

        parts = auth_header.split()

        if len(parts) != 2 or parts[0] != 'Bearer':
            return JsonResponse(
                {
                    'message':
                    'Authorization phai co dang Bearer <token>'
                },
                status=401
            )

        token = parts[1]

        try:
            access_token = AccessToken(token)

            request.user_id = access_token.get('idUser')
            request.user_name = access_token.get('userName')

        except TokenError:
            return JsonResponse(
                {'message': 'Token khong hop le hoac da het han'},
                status=401
            )

        return self.get_response(request)
