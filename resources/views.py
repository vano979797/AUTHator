from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from permissions.permissions import HasPermission


class ProjectViewSet(viewsets.ViewSet):
    """Mock-представление для проектов"""
    resource_code = 'projects'

    @action(detail=False, methods=['get'])
    def list_projects(self, request):
        """Получить список проектов"""
        self.action_code = 'read'

        projects = [
            {'id': 1, 'name': 'Проект А', 'description': 'Важный проект'},
            {'id': 2, 'name': 'Проект Б', 'description': 'Секретный проект'},
            {'id': 3, 'name': 'Проект В', 'description': 'Тестовый проект'},
        ]

        return Response(projects)

    @action(detail=False, methods=['post'])
    def create_project(self, request):
        """Создать проект"""
        self.action_code = 'create'

        project_data = request.data
        project_data['id'] = 100
        project_data['created_by'] = request.user.email

        return Response(project_data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['put'])
    def update_project(self, request, pk=None):
        """Обновить проект"""
        self.action_code = 'update'

        project_data = request.data
        project_data['id'] = pk
        project_data['updated_by'] = request.user.email

        return Response(project_data)

    @action(detail=True, methods=['delete'])
    def delete_project(self, request, pk=None):
        """Удалить проект"""
        self.action_code = 'delete'

        return Response({'message': f'Проект {pk} удален'})


class DocumentViewSet(viewsets.ViewSet):
    """Mock-представление для документов"""
    resource_code = 'documents'

    @action(detail=False, methods=['get'])
    def list_documents(self, request):
        """Получить список документов"""
        self.action_code = 'read'

        documents = [
            {'id': 1, 'title': 'Отчет за январь', 'type': 'PDF'},
            {'id': 2, 'title': 'Презентация', 'type': 'PPT'},
            {'id': 3, 'title': 'Техническое задание', 'type': 'DOC'},
        ]

        return Response(documents)


class AnalyticsView(APIView):
    """Mock-представление для аналитики (только для админов)"""
    resource_code = 'analytics'
    action_code = 'read'

    def get(self, request):
        """Получить аналитику"""
        analytics_data = {
            'total_users': 150,
            'active_projects': 42,
            'documents_count': 1234,
            'revenue': 5000000,
        }

        return Response(analytics_data)

ProjectViewSet.permission_classes = [HasPermission]
DocumentViewSet.permission_classes = [HasPermission]
AnalyticsView.permission_classes = [HasPermission]