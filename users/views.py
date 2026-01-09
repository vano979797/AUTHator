from rest_framework import views, generics, permissions, status
from rest_framework.response import Response
from .models import User, Token
from .serializers import (
    UserRegistrationSerializer,
    UserLoginSerializer,
    UserProfileSerializer,
    UserUpdateSerializer,
    TokenSerializer
)


class RegisterView(views.APIView):
    """Регистрация пользователя"""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            token = Token.create_token(user)

            return Response({
                'user': UserProfileSerializer(user).data,
                'token': TokenSerializer(token).data,
                'message': 'Регистрация успешна'
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(views.APIView):
    """Авторизация пользователя"""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            token = Token.create_token(user)

            return Response({
                'user': UserProfileSerializer(user).data,
                'token': TokenSerializer(token).data,
                'message': 'Вход выполнен успешно'
            })

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(views.APIView):
    """Выход из системы"""

    def post(self, request):
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if auth_header.startswith('Bearer '):
            token_key = auth_header.split(' ')[1]
            try:
                token = Token.objects.get(key=token_key, user=request.user)
                token.delete()
            except Token.DoesNotExist:
                pass

        return Response({'message': 'Выход выполнен успешно'})


class ProfileView(generics.RetrieveUpdateAPIView):
    """Просмотр и обновление профиля"""
    serializer_class = UserProfileSerializer
    update_serializer_class = UserUpdateSerializer

    def get_object(self):
        return self.request.user

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.update_serializer_class(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        return Response(UserProfileSerializer(instance).data)


class DeleteAccountView(views.APIView):
    """Мягкое удаление аккаунта"""

    def post(self, request):
        user = request.user
        user.soft_delete()

        Token.objects.filter(user=user).delete()

        return Response({
            'message': 'Аккаунт успешно удален',
            'deleted_at': user.deleted_at
        }, status=status.HTTP_200_OK)