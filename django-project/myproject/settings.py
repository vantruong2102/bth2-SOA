
"""
Django settings for myproject project.
"""

from pathlib import Path
import os


# Build paths inside the project
BASE_DIR = Path(__file__).resolve().parent.parent


# Cau hinh service dang chay
DJANGO_SERVICE = os.environ.get('DJANGO_SERVICE', 'auth')


# REST Framework
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (),
}


# Security
SECRET_KEY = 'django-insecure-9nw85j03w%6d$cvv61iw8y4!h1_&3g#)wkv(^a+7b&l#k4^$w'

DEBUG = True

ALLOWED_HOSTS = ['127.0.0.1', 'localhost']


# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    'rest_framework',

    # Auth Service - Bai 2
    'hello',

    # Product Service - Bai 3
    'products',

    # Order Service - Bai 4
    'orders',

    # Report Service - Bai 5
    'reports',
]


# Middleware
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',

    'hello.middleware.JWTMiddleware',
]


ROOT_URLCONF = 'myproject.urls'


TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]


WSGI_APPLICATION = 'myproject.wsgi.application'


# Database
DATABASES = {
    # Auth Service
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'dijango_db',
        'USER': 'postgres',
        'PASSWORD': '12345',
        'HOST': 'localhost',
        'PORT': '5432',
    },

    # Product Service
    'product_db': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'product_db',
        'USER': 'postgres',
        'PASSWORD': '12345',
        'HOST': 'localhost',
        'PORT': '5432',
    },

    # Order Service
    'orders': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'orders_db',
        'USER': 'postgres',
        'PASSWORD': '12345',
        'HOST': 'localhost',
        'PORT': '5432',
    },
    # Report Service
    'reports': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'reports_db',
        'USER': 'postgres',
        'PASSWORD': '12345',
        'HOST': 'localhost',
        'PORT': '5432',
},
}


# Database Routers
DATABASE_ROUTERS = [
    'myproject.database_router.ProductDatabaseRouter',
    'myproject.database_router.OrderDatabaseRouter',
    'myproject.database_router.ReportDatabaseRouter',
]


# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True


# Static files
STATIC_URL = 'static/'


# Email
MAILERS = {
    'default': {
        'BACKEND': 'django.core.mail.backends.console.EmailBackend',
    },
}
