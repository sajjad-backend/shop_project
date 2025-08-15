from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import UserRegistrationSerializer,VerifyCodeSerializer,LoginSerializer,ForgotPasswordRequestSerializer,ResetPasswordSerializer
from .models import OtpCode, SimpleToken, User
from .utils import send_otp_code  # تابع ارسال پیامک
import secrets
from django.utils import timezone
from django.contrib.auth.hashers import make_password
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import AllowAny
from rest_framework.permissions import IsAuthenticated


class UserRegisterView(APIView):
    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            phone = serializer.validated_data["phone_number"]
            full_name = serializer.validated_data["full_name"]
            email = serializer.validated_data["email"]

            # ساخت کد ۴ رقمی
            code = secrets.randbelow(9000) + 1000  # عدد بین 1000 تا 9999

            # حذف کدهای قبلی
            OtpCode.objects.filter(phone_number=phone).delete()

            # ذخیره OTP جدید
            OtpCode.objects.create(phone_number=phone, code=code)

            # ارسال کد به شماره
            send_otp_code(phone, code)

            # ذخیره اطلاعات در SimpleToken
            token = secrets.token_urlsafe(32)
            expires = timezone.now() + timezone.timedelta(minutes=10)

            SimpleToken.objects.create(
                token=token,
                user_data={
                    "phone_number": phone,
                    "full_name": full_name,
                    "email": email
                },
                expires=expires
            )

            return Response({
                "message": "کد تأیید ارسال شد.",
                "token": token
            }, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



class VerifyCodeView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = VerifyCodeSerializer(data=request.data)
        if serializer.is_valid():
            token = serializer.validated_data["token"]
            code = serializer.validated_data["code"]
            password = serializer.validated_data["password"]
            password2 = serializer.validated_data["password2"]

            if password != password2:
                return Response({"error": "رمز عبور و تکرار آن یکسان نیستند."}, status=400)

            try:
                temp_token = SimpleToken.objects.get(token=token, expires__gt=timezone.now())
            except SimpleToken.DoesNotExist:
                return Response({"error": "توکن نامعتبر یا منقضی شده است."}, status=400)

            user_data = temp_token.user_data
            phone = user_data["phone_number"]

            try:
                otp = OtpCode.objects.get(phone_number=phone, code=code)
                if not otp.is_valid():
                    return Response({"error": "کد منقضی شده است."}, status=400)
            except OtpCode.DoesNotExist:
                return Response({"error": "کد اشتباه است."}, status=400)

            user = User.objects.create(
                phone_number=phone,
                full_name=user_data["full_name"],
                email=user_data["email"],
                password=make_password(password)
            )

            otp.delete()
            temp_token.delete()

            refresh = RefreshToken.for_user(user)
            access_token = str(refresh.access_token)
            refresh_token = str(refresh)

            response = Response({
                "message": "ثبت‌نام با موفقیت انجام شد.",
                "access": access_token,
                "refresh": refresh_token,
            })

            # ذخیره هر دو توکن در کوکی HttpOnly
            response.set_cookie(
                key='access_token',
                value=access_token,
                httponly=True,
                secure=False,  # برای توسعه، در production بکن True
                samesite='Lax',
                max_age=60 * 60 * 24 * 30  # 30 روز
            )

            response.set_cookie(
                key='refresh_token',
                value=refresh_token,
                httponly=True,
                secure=False,  # برای توسعه، در production بکن True
                samesite='Lax',
                max_age=60 * 60 * 24 * 30  # 30 روز
            )

            return response

        return Response(serializer.errors, status=400)



class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data["user"]
            refresh = RefreshToken.for_user(user)

            response = Response({
                "message": "ورود با موفقیت انجام شد.",
                "access": str(refresh.access_token),
                "refresh": str(refresh),
            })

            # ذخیره در کوکی
            response.set_cookie(
                key='access_token',
                value=str(refresh.access_token),
                httponly=True,
                secure=False,
                samesite='Lax',
                max_age=60 * 60 * 24 * 30
            )
            response.set_cookie(
                key='refresh_token',
                value=str(refresh),
                httponly=True,
                secure=False,
                samesite='Lax',
                max_age=60 * 60 * 24 * 30
            )

            return response

        return Response(serializer.errors, status=400)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        response = Response({"message": "با موفقیت خارج شدید."})
        response.delete_cookie('access_token')
        response.delete_cookie('refresh_token')
        return response


class ForgotPasswordRequestView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ForgotPasswordRequestSerializer(data=request.data)
        if serializer.is_valid():
            phone = serializer.validated_data["phone_number"]

            # ساخت کد ۴ رقمی
            code = secrets.randbelow(9000) + 1000  # عدد بین 1000 تا 9999

            # حذف کدهای قبلی
            OtpCode.objects.filter(phone_number=phone).delete()

            # ذخیره OTP جدید
            OtpCode.objects.create(phone_number=phone, code=code)

            # ارسال کد به شماره
            send_otp_code(phone, code)

            # ساخت توکن موقت
            token = secrets.token_urlsafe(40)
            expires = timezone.now() + timezone.timedelta(minutes=10)

            # ذخیره توکن
            SimpleToken.objects.create(
                token=token,
                user_data={"phone_number": phone},
                expires=expires
            )

            return Response({
                "token": token,
                "message": "کد تایید ارسال شد."
            }, status=200)

        return Response(serializer.errors, status=400)

    

class ResetPasswordView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        if serializer.is_valid():
            token = serializer.validated_data["token"]
            code = serializer.validated_data["code"]
            password = serializer.validated_data["password"]

            try:
                temp_token = SimpleToken.objects.get(token=token, expires__gt=timezone.now())
            except SimpleToken.DoesNotExist:
                return Response({"error": "توکن نامعتبر یا منقضی شده."}, status=400)

            phone = temp_token.user_data.get("phone_number")

            try:
                otp = OtpCode.objects.get(phone_number=phone, code=code)
                if not otp.is_valid():
                    return Response({"error": "کد منقضی شده."}, status=400)
            except OtpCode.DoesNotExist:
                return Response({"error": "کد اشتباه است."}, status=400)

            user = User.objects.get(phone_number=phone)
            user.set_password(password)
            user.save()

            # پاکسازی
            otp.delete()
            temp_token.delete()

            return Response({"message": "رمز عبور با موفقیت تغییر کرد."})
        return Response(serializer.errors, status=400)
