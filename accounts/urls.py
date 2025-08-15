from django.urls import path
from . import views


app_name = 'accounts'
urlpatterns = [
   path('login/', views.LoginView.as_view(), name='user_login'),
   path('logout/', views.LogoutView.as_view(), name='user_logout'),
	path('register/', views.UserRegisterView.as_view(), name='user_register'),
	path('verify/', views.VerifyCodeView.as_view(), name='verify_code'),
   path('forgot-password/', views.ForgotPasswordRequestView.as_view(), name='forgot_password_request'),
   path('reset-password/', views.ResetPasswordView.as_view(), name='reset_password'),
   # path("update-profile/", views.UserUpdateView.as_view(), name="update_profile"),
	#path('resend-otp/', views.ResendOtpView.as_view(), name='resend_otp'),
   # path('profile/', views.UserProfileView.as_view(), name='user_profile'),

]