from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import AuthenticationFailed

def get_tokens_for_user(user):
    if not user.is_active:
      raise AuthenticationFailed("User is not active")

    refresh = RefreshToken.for_user(user)

    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }

# from django.contrib.auth import get_user_model
#  from rest_framework_simplejwt.tokens import RefreshToken
# from rest_framework_simplejwt.exceptions import AuthenticationFailed
# user = User.objects.create_user(username="User8", password="admin786")
# from tasks.utils import get_tokens_for_user
# tokens = get_tokens_for_user(user)