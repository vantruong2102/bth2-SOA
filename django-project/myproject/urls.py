
import os
from django.contrib import admin
from django.urls import path, include

SERVICE = os.environ.get('DJANGO_SERVICE', 'auth')

urlpatterns = [
    path('admin/', admin.site.urls),
]

if SERVICE == 'product':
    urlpatterns += [
        path('', include('products.urls')),
    ]

elif SERVICE == 'order':
    urlpatterns += [
        path('', include('orders.urls')),
    ]

else:
    urlpatterns += [
        path('', include('hello.urls')),
    ]
