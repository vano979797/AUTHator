from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from users.views import (
    RegisterView, LoginView, LogoutView,
    ProfileView, DeleteAccountView
)
from permissions.views import (
    ResourceViewSet, ActionViewSet,
    PermissionGroupViewSet, PermissionViewSet,
    UserPermissionGroupViewSet, PermissionCheckView,
    UserPermissionsView
)

router = DefaultRouter()
router.register(r'permissions/resources', ResourceViewSet)
router.register(r'permissions/actions', ActionViewSet)
router.register(r'permissions/groups', PermissionGroupViewSet)
router.register(r'permissions/permissions', PermissionViewSet)
router.register(r'permissions/user-groups', UserPermissionGroupViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),

    path('api/auth/register/', RegisterView.as_view(), name='register'),
    path('api/auth/login/', LoginView.as_view(), name='login'),
    path('api/auth/logout/', LogoutView.as_view(), name='logout'),
    path('api/auth/profile/', ProfileView.as_view(), name='profile'),
    path('api/auth/delete-account/', DeleteAccountView.as_view(), name='delete-account'),

    path('api/permissions/check/', PermissionCheckView.as_view(), name='permission-check'),

    path('api/permissions/user/<int:user_id>/', UserPermissionsView.as_view(), name='user-permissions'),
    path('api/permissions/me/', UserPermissionsView.as_view(), name='my-permissions'),

    path('api/', include(router.urls)),
]