from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from permissions.models import Resource, Action, Role, Permission, UserRole
from users.models import Token
from django.utils import timezone
from datetime import timedelta

User = get_user_model()


class Command(BaseCommand):
    help = 'Заполняет базу данных тестовыми данными'

    def handle(self, *args, **options):
        self.stdout.write('Создание тестовых данных...')

        admin_user, created = User.objects.get_or_create(
            email='admin@example.com',
            defaults={
                'first_name': 'Админ',
                'last_name': 'Админов',
                'patronymic': 'Админович',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(f'Создан администратор: {admin_user.email}')

        regular_user, created = User.objects.get_or_create(
            email='user@example.com',
            defaults={
                'first_name': 'Иван',
                'last_name': 'Иванов',
                'patronymic': 'Иванович',
            }
        )
        if created:
            regular_user.set_password('user123')
            regular_user.save()
            self.stdout.write(f'Создан пользователь: {regular_user.email}')

        manager_user, created = User.objects.get_or_create(
            email='manager@example.com',
            defaults={
                'first_name': 'Петр',
                'last_name': 'Петров',
                'patronymic': 'Петрович',
            }
        )
        if created:
            manager_user.set_password('manager123')
            manager_user.save()
            self.stdout.write(f'Создан менеджер: {manager_user.email}')

        resources_data = [
            {'name': 'Проекты', 'code': 'projects', 'description': 'Управление проектами'},
            {'name': 'Документы', 'code': 'documents', 'description': 'Управление документами'},
            {'name': 'Пользователи', 'code': 'users', 'description': 'Управление пользователями'},
            {'name': 'Аналитика', 'code': 'analytics', 'description': 'Просмотр аналитики'},
            {'name': 'Разрешения', 'code': 'permissions', 'description': 'Управление разрешениями'},
        ]

        resources = {}
        for data in resources_data:
            resource, created = Resource.objects.get_or_create(
                code=data['code'],
                defaults=data
            )
            resources[data['code']] = resource
            if created:
                self.stdout.write(f'Создан ресурс: {resource.name}')

        actions_data = [
            {'name': 'Чтение', 'code': 'read'},
            {'name': 'Создание', 'code': 'create'},
            {'name': 'Обновление', 'code': 'update'},
            {'name': 'Удаление', 'code': 'delete'},
            {'name': 'Управление', 'code': 'manage'},
        ]

        actions = {}
        for data in actions_data:
            action, created = Action.objects.get_or_create(
                code=data['code'],
                defaults=data
            )
            actions[data['code']] = action
            if created:
                self.stdout.write(f'Создано действие: {action.name}')

        roles_data = [
            {
                'name': 'Администратор',
                'code': 'admin',
                'description': 'Полный доступ ко всем ресурсам',
                'is_default': False
            },
            {
                'name': 'Менеджер',
                'code': 'manager',
                'description': 'Доступ к управлению проектами и документами',
                'is_default': False
            },
            {
                'name': 'Пользователь',
                'code': 'user',
                'description': 'Базовый доступ',
                'is_default': True
            },
        ]

        roles = {}
        for data in roles_data:
            role, created = Role.objects.get_or_create(
                code=data['code'],
                defaults=data
            )
            roles[data['code']] = role
            if created:
                self.stdout.write(f'Создана роль: {role.name}')

        UserRole.objects.get_or_create(user=admin_user, role=roles['admin'])
        UserRole.objects.get_or_create(user=manager_user, role=roles['manager'])
        UserRole.objects.get_or_create(user=regular_user, role=roles['user'])

        admin_permissions = []
        for resource in resources.values():
            for action in actions.values():
                permission, created = Permission.objects.get_or_create(
                    role=roles['admin'],
                    resource=resource,
                    action=action
                )
                if created:
                    admin_permissions.append(permission)

        self.stdout.write(f'Создано {len(admin_permissions)} разрешений для администратора')

        manager_permissions_data = [
            ('projects', 'read'),
            ('projects', 'create'),
            ('projects', 'update'),
            ('documents', 'read'),
            ('documents', 'create'),
            ('documents', 'update'),
        ]

        manager_permissions = []
        for resource_code, action_code in manager_permissions_data:
            permission, created = Permission.objects.get_or_create(
                role=roles['manager'],
                resource=resources[resource_code],
                action=actions[action_code]
            )
            if created:
                manager_permissions.append(permission)

        self.stdout.write(f'Создано {len(manager_permissions)} разрешений для менеджера')

        user_permissions_data = [
            ('projects', 'read'),
            ('documents', 'read'),
        ]

        user_permissions = []
        for resource_code, action_code in user_permissions_data:
            permission, created = Permission.objects.get_or_create(
                role=roles['user'],
                resource=resources[resource_code],
                action=actions[action_code]
            )
            if created:
                user_permissions.append(permission)

        self.stdout.write(f'Создано {len(user_permissions)} разрешений для пользователя')

        for user in [admin_user, regular_user, manager_user]:
            token = Token.create_token(user)
            self.stdout.write(f'Токен для {user.email}: {token.key}')

        self.stdout.write(self.style.SUCCESS('Тестовые данные успешно созданы!'))
        self.stdout.write('\nДанные для тестирования:')
        self.stdout.write('1. Администратор: admin@example.com / admin123')
        self.stdout.write('2. Менеджер: manager@example.com / manager123')
        self.stdout.write('3. Пользователь: user@example.com / user123')