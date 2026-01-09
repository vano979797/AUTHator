from django.db import models
from django.utils import timezone
from users.models import User


class Resource(models.Model):
    """Ресурс системы"""
    name = models.CharField(max_length=100, verbose_name='Название')
    code = models.CharField(max_length=50, unique=True, verbose_name='Код')
    description = models.TextField(blank=True, verbose_name='Описание')

    class Meta:
        verbose_name = 'Ресурс'
        verbose_name_plural = 'Ресурсы'

    def __str__(self):
        return f'{self.name} ({self.code})'


class Action(models.Model):
    """Действие с ресурсом"""
    name = models.CharField(max_length=50, verbose_name='Название')
    code = models.CharField(max_length=30, unique=True, verbose_name='Код')

    class Meta:
        verbose_name = 'Действие'
        verbose_name_plural = 'Действия'

    def __str__(self):
        return self.name


class PermissionGroup(models.Model):
    """
    Группа разрешений (вместо жестких ролей)
    Просто, но гибко
    """
    name = models.CharField(max_length=100, verbose_name='Название')
    code = models.CharField(max_length=50, unique=True, verbose_name='Код')
    description = models.TextField(blank=True, verbose_name='Описание')

    parent = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='children',
        verbose_name='Родительская группа'
    )

    is_active = models.BooleanField(default=True, verbose_name='Активна')

    class Meta:
        verbose_name = 'Группа разрешений'
        verbose_name_plural = 'Группы разрешений'

    def __str__(self):
        return self.name

    def get_all_permissions(self, include_parents=True):
        """Получить все разрешения группы (с учетом наследования)"""
        permissions = list(self.permissions.all())

        if include_parents and self.parent:
            parent_permissions = self.parent.get_all_permissions(include_parents=True)
            permissions.extend(parent_permissions)

        seen = set()
        unique_permissions = []
        for perm in permissions:
            key = (perm.resource_id, perm.action_id)
            if key not in seen:
                seen.add(key)
                unique_permissions.append(perm)

        return unique_permissions


class Permission(models.Model):
    """Разрешение: Группа может Действие над Ресурсом"""
    group = models.ForeignKey(
        PermissionGroup,
        on_delete=models.CASCADE,
        related_name='permissions'
    )
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE)
    action = models.ForeignKey(Action, on_delete=models.CASCADE)

    conditions = models.JSONField(default=dict, blank=True, verbose_name='Условия')

    class Meta:
        verbose_name = 'Разрешение'
        verbose_name_plural = 'Разрешения'
        unique_together = ['group', 'resource', 'action']

    def __str__(self):
        return f'{self.group.name} → {self.action.name} {self.resource.name}'


class UserPermissionGroup(models.Model):
    """Пользователь принадлежит к группе разрешений"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='permission_groups')
    group = models.ForeignKey(PermissionGroup, on_delete=models.CASCADE, related_name='user_memberships')

    # Кто назначил
    assigned_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_groups',
        verbose_name='Назначено'
    )

    class Meta:
        verbose_name = 'Группа пользователя'
        verbose_name_plural = 'Группы пользователей'
        unique_together = ['user', 'group']

    def __str__(self):
        return f'{self.user.email} - {self.group.name}'