from django.http import JsonResponse
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework_simplejwt.exceptions import TokenError


class JWTMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        # Không kiểm tra JWT cho API đăng nhập
        if request.path == '/':
            return self.get_response(request)

        # Không kiểm tra JWT cho admin
        if request.path.startswith('/admin/'):
            return self.get_response(request)

        # Lấy Authorization Header
        auth_header = request.headers.get('Authorization')

        if not auth_header:
            return JsonResponse(
                {
                    "message": "Thiếu Authorization Token"
                },
                status=401
            )

        # Kiểm tra dạng Bearer token
        parts = auth_header.split()

        if len(parts) != 2 or parts[0] != 'Bearer':
            return JsonResponse(
                {
                    "message": "Authorization phải có dạng Bearer <token>"
                },
                status=401
            )

        token = parts[1]

        try:
            access_token = AccessToken(token)

            request.user_id = access_token.get("idUser")
            request.user_name = access_token.get("userName")

        except TokenError:
            return JsonResponse(
                {
                    "message": "Token không hợp lệ hoặc đã hết hạn"
                },
                status=401
            )

        return self.get_response(request)