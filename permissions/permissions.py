from rest_framework import permissions
from django.utils import timezone
from .models import UserPermissionGroup, Permission


class HasPermission(permissions.BasePermission):
    """
    Проверка прав через группы разрешений
    """

    def has_permission(self, request, view):
        resource_code = getattr(view, 'resource_code', None)
        action_code = getattr(view, 'action_code', None)

        if not resource_code or not action_code:
            return True

        if not request.user or not request.user.is_authenticated:
            return False

        if not request.user.is_active:
            return False

        if request.user.is_superuser:
            return True

        return self._check_access(request.user, resource_code, action_code)

    def _check_access(self, user, resource_code, action_code):
        """Проверка доступа через группы"""
        user_groups = UserPermissionGroup.objects.filter(
            user=user
        ).select_related('group')

        for user_group in user_groups:
            group = user_group.group
            if not group.is_active:
                continue

            permissions = group.get_all_permissions()

            for perm in permissions:
                if (perm.resource.code == resource_code and
                        perm.action.code == action_code):
                    if perm.conditions and not self._check_conditions(perm.conditions, user):
                        continue
                    return True

        return False

    def _check_conditions(self, conditions, user):
        """Проверка условий """
        if not conditions:
            return True

        if conditions.get('owner_only'):
            pass

        if conditions.get('department'):
            if hasattr(user, 'department'):
                return user.department == conditions['department']

        return True

def check_permission(user, resource_code, action_code):
    """Проверить права в коде"""
    checker = HasPermission()
    return checker._check_access(user, resource_code, action_code)