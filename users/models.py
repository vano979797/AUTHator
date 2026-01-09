from datetime import timedelta

from django.utils import timezone
import secrets

from django.db import models
from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin
)
from django.db import models


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email обязателен')

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True, verbose_name='Email')
    first_name = models.CharField(max_length=30, verbose_name='Имя')
    last_name = models.CharField(max_length=30, verbose_name='Фамилия')
    patronymic = models.CharField(max_length=30, blank=True, verbose_name='Отчество')

    is_active = models.BooleanField(default=True, verbose_name='Активный')
    is_staff = models.BooleanField(default=False, verbose_name='Работник')
    is_superuser = models.BooleanField(default=False, verbose_name='Админ')

    date_joined = models.DateTimeField(default=timezone.now, verbose_name='Дата регистрации')
    deleted_at = models.DateTimeField(null=True, blank=True, verbose_name='Дата удаления')
    profile_updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата последнего изменения')

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return f'{self.last_name} {self.first_name} ({self.email})'

    def update_profile(self, **kwargs):
        """
        Изменение профиля с фиксацией времени изменения
        Возвращает True если были изменения, False если нет
        """
        changed = False
        allowed_fields = ('first_name', 'last_name', 'patronymic')

        for field, new_value in kwargs.items():
            if field in allowed_fields and hasattr(self, field):
                old_value = getattr(self, field)
                if old_value != new_value:
                    setattr(self, field, new_value)
                    changed = True

        if changed:
            self.profile_updated_at = timezone.now()
            self.save(update_fields=allowed_fields + ['profile_updated_at'])

        return changed

    def soft_delete(self):
        """Мягкое удаление пользователя"""
        self.is_active = False
        self.deleted_at = timezone.now()
        self.save()


class Token(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tokens')
    key = models.CharField(max_length=64, unique=True, verbose_name='Ключ')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создан')
    expires_at = models.DateTimeField(verbose_name='Истекает')
    last_used = models.DateTimeField(auto_now=True, verbose_name='Последнее использование')

    class Meta:
        verbose_name = 'Токен'
        verbose_name_plural = 'Токены'

    def __str__(self):
        return f'{self.user.email} - {self.key[:10]}...'

    @classmethod
    def generate_key(cls):
        return secrets.token_hex(32)

    def is_expired(self):
        return timezone.now() > self.expires_at

    def refresh(self, expires_delta=timedelta(days=7)):
        self.expires_at = timezone.now() + expires_delta
        self.save()

    @classmethod
    def create_token(cls, user, expires_delta=timedelta(days=7)):
        """Создание нового токена"""
        key = cls.generate_key()
        expires_at = timezone.now() + expires_delta

        cls.objects.filter(user=user).update(expires_at=timezone.now())

        token = cls.objects.create(
            user=user,
            key=key,
            expires_at=expires_at
        )
        return token