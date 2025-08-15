from rest_framework import serializers
from django.contrib.auth import authenticate
from django.utils.translation import gettext_lazy as _
from django.contrib.auth import get_user_model
User = get_user_model()
 

class UserRegistrationSerializer(serializers.Serializer):
    phone_number = serializers.CharField()
    full_name = serializers.CharField()
    email = serializers.EmailField()



class VerifyCodeSerializer(serializers.Serializer):
    code = serializers.CharField()
    password = serializers.CharField(write_only=True)
    password2 = serializers.CharField(write_only=True)
    token = serializers.CharField()

    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError("رمز عبور با تکرار آن یکسان نیست.")
        return data


class LoginSerializer(serializers.Serializer):
    phone_number = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        phone = attrs.get("phone_number")
        password = attrs.get("password")

        if phone and password:
            user = authenticate(phone_number=phone, password=password)
            if not user:
                raise serializers.ValidationError(
                    _("شماره تلفن یا رمز عبور اشتباه است."),
                    code="authorization"
                )
            attrs["user"] = user
            return attrs

        raise serializers.ValidationError(_("باید شماره تلفن و رمز وارد شود."))


class ForgotPasswordRequestSerializer(serializers.Serializer):
    phone_number = serializers.CharField()

    def validate_phone_number(self, value):
        if not User.objects.filter(phone_number=value).exists():
            raise serializers.ValidationError("کاربری با این شماره یافت نشد.")
        return value


class ResetPasswordSerializer(serializers.Serializer):
    token = serializers.CharField()
    code = serializers.CharField()
    password = serializers.CharField()
    password2 = serializers.CharField()

    def validate(self, data):
        if data["password"] != data["password2"]:
            raise serializers.ValidationError("رمز عبورهای وارد شده یکسان نیستند.")
        return data
