# Devices app URLs
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.devices.views import (
    TongtongLockViewSet, TuyaRelayViewSet,
    DeviceOperationLogViewSet, DeviceAlertViewSet
)

router = DefaultRouter()
router.register(r'tongtong', TongtongLockViewSet, basename='tongtong-lock')
router.register(r'tuya', TuyaRelayViewSet, basename='tuya-relay')
router.register(r'operation-logs', DeviceOperationLogViewSet, basename='device-log')
router.register(r'alerts', DeviceAlertViewSet, basename='device-alert')

urlpatterns = [
    path('', include(router.urls)),
]
