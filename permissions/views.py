from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db import transaction

from .models import Resource, Action, PermissionGroup, Permission, UserPermissionGroup
from .serializers import (
    ResourceSerializer, ActionSerializer, PermissionGroupSerializer,
    PermissionSerializer, UserPermissionGroupSerializer,
    BulkAssignmentSerializer, PermissionCheckSerializer
)
from .permissions import HasPermission
from users.models import User


class ResourceViewSet(viewsets.ModelViewSet):
    queryset = Resource.objects.all()
    serializer_class = ResourceSerializer
    permission_classes = [HasPermission]
    resource_code = 'resources'
    action_code = 'manage'


class ActionViewSet(viewsets.ModelViewSet):
    queryset = Action.objects.all()
    serializer_class = ActionSerializer
    permission_classes = [HasPermission]
    resource_code = 'actions'
    action_code = 'manage'


class PermissionGroupViewSet(viewsets.ModelViewSet):
    queryset = PermissionGroup.objects.all()
    serializer_class = PermissionGroupSerializer
    permission_classes = [HasPermission]
    resource_code = 'permission_groups'
    action_code = 'manage'

    @action(detail=True, methods=['get'])
    def permissions(self, request, pk=None):
        """Получить разрешения группы"""
        group = self.get_object()
        permissions = group.permissions.all()
        serializer = PermissionSerializer(permissions, many=True)
        return Response(serializer.data)


class PermissionViewSet(viewsets.ModelViewSet):
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [HasPermission]
    resource_code = 'permissions'
    action_code = 'manage'


class UserPermissionGroupViewSet(viewsets.ModelViewSet):
    queryset = UserPermissionGroup.objects.all()
    serializer_class = UserPermissionGroupSerializer
    permission_classes = [HasPermission]
    resource_code = 'user_permission_groups'
    action_code = 'manage'

    @action(detail=False, methods=['post'])
    def bulk_assign(self, request):
        """Массовое назначение группы"""
        serializer = BulkAssignmentSerializer(data=request.data)
        if serializer.is_valid():
            user_ids = serializer.validated_data['user_ids']
            group_id = serializer.validated_data['group_id']

            assignments = []
            with transaction.atomic():
                for user_id in user_ids:
                    assignment, created = UserPermissionGroup.objects.get_or_create(
                        user_id=user_id,
                        group_id=group_id,
                        defaults={'assigned_by': request.user}
                    )
                    assignments.append(assignment)

            return Response(
                UserPermissionGroupSerializer(assignments, many=True).data,
                status=status.HTTP_201_CREATED
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'])
    def bulk_remove(self, request):
        """Массовое удаление назначений"""
        serializer = BulkAssignmentSerializer(data=request.data)
        if serializer.is_valid():
            user_ids = serializer.validated_data['user_ids']
            group_id = serializer.validated_data['group_id']

            deleted_count, _ = UserPermissionGroup.objects.filter(
                user_id__in=user_ids,
                group_id=group_id
            ).delete()

            return Response({
                'message': f'Удалено {deleted_count} назначений'
            })

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PermissionCheckView(APIView):
    """Проверить, есть ли у пользователя право"""
    permission_classes = [HasPermission]

    def post(self, request):
        serializer = PermissionCheckSerializer(data=request.data)
        if serializer.is_valid():
            from .permissions import HasPermission

            resource_code = serializer.validated_data['resource_code']
            action_code = serializer.validated_data['action_code']
            user_id = serializer.validated_data.get('user_id')

            user = request.user if not user_id else User.objects.get(id=user_id)

            checker = HasPermission()
            has_access = checker._check_access(user, resource_code, action_code, request)

            return Response({
                'has_access': has_access,
                'user_id': user.id,
                'resource_code': resource_code,
                'action_code': action_code
            })

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class UserPermissionsView(APIView):
    """Получить все права пользователя"""
    permission_classes = [HasPermission]

    def get(self, request, user_id=None):
        if user_id and request.user.is_staff:
            target_user = User.objects.get(id=user_id)
        else:
            target_user = request.user

        user_groups = UserPermissionGroup.objects.filter(user=target_user)

        all_permissions = []
        for user_group in user_groups:
            permissions = user_group.group.get_all_permissions()
            for perm in permissions:
                all_permissions.append({
                    'resource': perm.resource.code,
                    'action': perm.action.code,
                    'group': user_group.group.name
                })

        unique_permissions = []
        seen = set()
        for perm in all_permissions:
            key = (perm['resource'], perm['action'])
            if key not in seen:
                seen.add(key)
                unique_permissions.append(perm)

        return Response({
            'user_id': target_user.id,
            'user_email': target_user.email,
            'permissions': unique_permissions,
            'permissions_count': len(unique_permissions),
            'groups_count': user_groups.count()
        })