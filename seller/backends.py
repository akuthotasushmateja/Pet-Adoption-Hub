from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model

CustomUser = get_user_model()


class CustomAuthBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        try:
            user = CustomUser.objects.filter(seller_id=username).first() or CustomUser.objects.filter(email=username).first()

            if user and user.check_password(password):
                return user
        except CustomUser.DoesNotExist:
            return None
