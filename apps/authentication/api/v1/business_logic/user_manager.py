from typing import Optional, Dict

from django.contrib.auth.models import BaseUserManager, User
from rest_framework_simplejwt.tokens import RefreshToken


class UserManager(BaseUserManager):

    def create_user(self, username, password=None, **extra_fields) -> User:

        if not username:
            raise ValueError("Username is required")

        username = username.lower().strip()
        user = self.model(username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def authenticate(self, username: str, password: str) -> Optional[User]:
        user = self.filter(username=username.lower(), is_active=True).first()
        if user and user.check_password(password):
            return user

        return None

    def reset_password(self, username: str, new_password: str) -> Optional["User"]:
        user = self.filter(username=username.lower(), is_active=True).first()
        if not user:
            return None

        user.set_password(new_password)
        user.save(using=self._db)
        return user

    @staticmethod
    def get_tokens_for_user(user: User) -> Dict[str, str]:
        refresh = RefreshToken.for_user(user)
        return {
            "access_token": str(refresh.access_token),
            "refresh_token": str(refresh),
        }
