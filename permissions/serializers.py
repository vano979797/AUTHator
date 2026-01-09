from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Resource, Action, PermissionGroup, Permission, UserPermissionGroup

User = get_user_model()


class ResourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resource
        fields = ('id', 'name', 'code', 'description')
        read_only_fields = ('id')


class ActionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Action
        fields = ('id', 'name', 'code')
        read_only_fields = ['id']


class PermissionGroupSerializer(serializers.ModelSerializer):
    parent_name = serializers.CharField(source='parent.name', read_only=True)

    class Meta:
        model = PermissionGroup
        fields = ('id', 'name', 'code', 'description', 'parent', 'parent_name', 'is_active')
        read_only_fields = ['id']

    def validate_parent(self, value):
        if value and value == self.instance:
            raise serializers.ValidationError('Группа не может быть родителем самой себя')
        return value


class PermissionSerializer(serializers.ModelSerializer):
    group_name = serializers.CharField(source='group.name', read_only=True)
    resource_name = serializers.CharField(source='resource.name', read_only=True)
    action_name = serializers.CharField(source='action.name', read_only=True)

    class Meta:
        model = Permission
        fields = ('id', 'group', 'group_name', 'resource', 'resource_name',
                  'action', 'action_name', 'conditions')
        read_only_fields = ['id']


class UserPermissionGroupSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source='user.email', read_only=True)
    user_name = serializers.SerializerMethodField()
    group_name = serializers.CharField(source='group.name', read_only=True)
    assigned_by_email = serializers.EmailField(source='assigned_by.email', read_only=True)

    class Meta:
        model = UserPermissionGroup
        fields = ('id', 'user', 'user_email', 'user_name', 'group', 'group_name',
                  'assigned_by', 'assigned_by_email', 'created_at')
        read_only_fields = ['id', 'created_at']

    def get_user_name(self, obj):
        if obj.user:
            return f"{obj.user.last_name} {obj.user.first_name}"
        return ""

    def create(self, validated_data):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            validated_data['assigned_by'] = request.user
        return super().create(validated_data)


class BulkAssignmentSerializer(serializers.Serializer):
    """Для массового назначения групп"""
    user_ids = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1
    )
    group_id = serializers.IntegerField()

    def validate_user_ids(self, value):
        """Проверяем, что все пользователи существуют"""
        existing_users = User.objects.filter(id__in=value).values_list('id', flat=True)
        existing_ids = set(existing_users)

        non_existent = set(value) - existing_ids
        if non_existent:
            raise serializers.ValidationError(
                f'Пользователи с ID {list(non_existent)} не существуют'
            )
        return value

    def validate_group_id(self, value):
        """Проверяем, что группа существует"""
        try:
            PermissionGroup.objects.get(id=value)
            return value
        except PermissionGroup.DoesNotExist:
            raise serializers.ValidationError(f'Группа с ID {value} не существует')


class PermissionCheckSerializer(serializers.Serializer):
    """Для проверки прав"""
    resource_code = serializers.CharField()
    action_code = serializers.CharField()
    user_id = serializers.IntegerField(required=False)

    def validate(self, data):
        from .models import Resource, Action

        try:
            Resource.objects.get(code=data['resource_code'])
        except Resource.DoesNotExist:
            raise serializers.ValidationError({
                'resource_code': f"Ресурс '{data['resource_code']}' не существует"
            })

        try:
            Action.objects.get(code=data['action_code'])
        except Action.DoesNotExist:
            raise serializers.ValidationError({
                'action_code': f"Действие '{data['action_code']}' не существует"
            })

        return data