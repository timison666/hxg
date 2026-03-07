"""
URL configuration for chess_card_room project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

# API Schema
schema_view = get_schema_view(
    openapi.Info(
        title="棋牌室预约管理系统 API",
        default_version='v1',
        description="单门店自助棋牌室预约管理系统 API 文档",
        terms_of_service="https://www.example.com/terms/",
        contact=openapi.Contact(email="admin@chessroom.com"),
        license=openapi.License(name="BSD License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # API Documentation
    path('api/docs/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('api/redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    
    # API URLs
    path('api/users/', include('apps.users.urls')),
    path('api/rooms/', include('apps.rooms.urls')),
    path('api/orders/', include('apps.orders.urls')),
    path('api/devices/', include('apps.devices.urls')),
    path('api/marketing/', include('apps.marketing.urls')),
    path('api/system/', include('apps.system.urls')),
]

# Media files
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
