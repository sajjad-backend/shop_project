from django.contrib.auth.models import BaseUserManager

class UserManager(BaseUserManager):
    def create_user(self, phone_number, full_name, email, password):
        """ایجاد و ذخیره یک کاربر معمولی با شماره تلفن و نام کامل"""
        if not phone_number:
            raise ValueError("وارد کردن شماره تلفن ضروری است")

        if not email:
            raise ValueError("وارد کردن ایمیل ضروری است")


        if not full_name:
            raise ValueError("وارد کردن نام و نام خانوادگی ضروری است")


        user = self.model(
            phone_number=phone_number,
            full_name=full_name,
            email=self.normalize_email(email) if email else None,
        )
        user.set_password(password)
        user.is_active = True
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_number, full_name, email, password):
        """ایجاد و ذخیره یک کاربر ادمین"""
        user = self.create_user(phone_number, full_name, email, password)
        user.is_admin = True
        user.save(using=self._db)
        return user
