# AUTHator

# Система аутентификации и авторизации

Обзор проекта

AUTHator - это собственная система аутентификации и авторизации, построенная на Django и DRF. 
Система реализует гибкую модель управления доступом на основе групп разрешений (Permission Groups) вместо  жестких ролей.

### Основные сущности:
    Resource - что защищаем (projects, documents, users)
    Action - что можно делать (read, create, update, delete)
    PermissionGroup - гибкие группы ролей
    Permission - связка: Группа → Действие → Ресурс (+ условия)
    UserPermissionGroup - пользователь принадлежит к группе

### Логика проверки доступа:

1. При запросе к ресурсу система:
   - Проверяет аутентификацию по токену
   - Определяет пользователя
   - Получает все роли пользователя
   - Проверяет, есть ли у любой из ролей пользователя разрешение на запрашиваемое действие с ресурсом

2. Если разрешение найдено - доступ разрешен
3. Если пользователь не аутентифицирован - 401
4. Если пользователь аутентифицирован, но нет разрешения - 403

### Основные API эндпоинты
Аутентификация
POST   /api/auth/register/ 
POST   /api/auth/login/ 
GET    /api/auth/profile/
POST   /api/auth/logout/    

### Управление доступом
POST   /api/permissions/check/
GET    /api/permissions/me/
POST   /api/permissions/user-groups/bulk_assign/

### Как работает проверка прав
В API View:

```python
class ProjectView(APIView):
    permission_classes = [HasPermission]
    resource_code = 'projects'
    action_code = 'read'  # или динамически по методу
    
    def get(self, request):
        # только с projects.read
        return Response(...)
```

### Регистрация и вход:

```python
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"email": "user@test.com", "password": "pass123", ...}'

curl -X POST http://localhost:8000/api/auth/login/ \
  -d '{"email": "user@test.com", "password": "pass123"}'
```

### Проверка прав:
```python
curl -X POST http://localhost:8000/api/permissions/check/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{"resource_code": "projects", "action_code": "create"}'
```

### Ошибки доступа
    401 Unauthorized - невалидный/отсутствующий токен
    403 Forbidden - токен валиден, но нет нужных прав
    400 Bad Request - неверные данные запроса