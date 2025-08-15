from kavenegar import KavenegarAPI, APIException, HTTPException

def send_otp_code(phone_number, code):
    """
    ارسال کد OTP با استفاده از سرویس کاوه نگار
    phone_number: شماره گیرنده
    code: کد تأیید OTP
    """
    try:
        api = KavenegarAPI('...')
        params = {
            'sender': '2000660110',  # شماره ارسال‌کننده اختصاصی شما در کاوه نگار
            'receptor': phone_number,  # شماره تلفن گیرنده
            'message': f'{code} کد تأیید شما'  # متن پیام ارسالی
        }
        response = api.sms_send(params)
        print("✅ پیامک با موفقیت ارسال شد:", response)
        return True
    except APIException as e:
        print(f"❌ خطای API کاوه نگار: {e}")
        return False
    except HTTPException as e:
        print(f"❌ خطای HTTP در ارسال پیام: {e}")
        return False
