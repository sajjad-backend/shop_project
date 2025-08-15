from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from .models import SimpleToken

class SimpleTokenAuthentication(BaseAuthentication):
    def authenticate(self, request):
        token = request.headers.get('Authorization')

        if not token:
            return None  # این یعنی اگر توکن نبود، اجازه دهید درخواست ادامه یابد

        try:
            # پیدا کردن توکن در دیتابیس
            simple_token = SimpleToken.objects.get(token=token)

            # بررسی اعتبار توکن
            if simple_token.is_expired():
                raise AuthenticationFailed('Token has expired.')

        except SimpleToken.DoesNotExist:
            raise AuthenticationFailed('Invalid token.')

        # اگر توکن معتبر بود، کاربر را باز می‌گرداند
        return (simple_token.user, token)  # بازگشت کاربر و توکن به عنوان نتیجه احراز هویت
