from django.http import HttpResponse
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from rest_framework_simplejwt.tokens import AccessToken

from .models import User


@api_view(['POST'])
def login(request):

    userName = request.data.get('userName')
    password = request.data.get('password')

    if not userName or not password:
        return Response(
            {"message": "Thiếu userName hoặc password"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        user = User.objects.get(userName=userName)
    except User.DoesNotExist:
        return Response(
            {"message": "Sai tài khoản hoặc mật khẩu"},
            status=status.HTTP_401_UNAUTHORIZED
        )

    if user.password != password:
        return Response(
            {"message": "Sai tài khoản hoặc mật khẩu"},
            status=status.HTTP_401_UNAUTHORIZED
        )

    token = AccessToken()

    token["idUser"] = user.idUser
    token["userName"] = user.userName

    token_string = str(token)

    user.token = token_string
    user.save()

    return Response({
        "message": "Đăng nhập thành công",
        "userName": user.userName,
        "token": token_string
    })

@api_view(['POST'])
def auth(request):

    return Response({
        "message": "Token hợp lệ",
        "idUser": request.user_id,
        "userName": request.user_name
    })

def hello(request):

        return HttpResponse("Hello World!")