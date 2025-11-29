from django.urls import path

from .views import (
    RegisterView,
    LoginView,
    LogoutView,
    MeView,
    UpdateProfileView,
    ChangePasswordView,
    ForgotPasswordView,
    VerifyOTPView,
    ResetPasswordView,
)
from .views_diabetes import DiabetesPredictionView


urlpatterns = [
    # Auth core
    path("auth/register/", RegisterView.as_view(), name="auth-register"),
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("auth/logout/", LogoutView.as_view(), name="auth-logout"),
    path("auth/me/", MeView.as_view(), name="auth-me"),
    path("auth/update-profile/", UpdateProfileView.as_view(), name="auth-update-profile"),
    path("auth/change-password/", ChangePasswordView.as_view(), name="auth-change-password"),

    # Diabetes Prediction
    path("predict/diabetes/", DiabetesPredictionView.as_view(), name="predict-diabetes"),

    # Legacy paths kept for compatibility (can be removed later)
    path("user/me/", MeView.as_view(), name="user-me"),
    path("user/update/", UpdateProfileView.as_view(), name="user-update"),
    path("user/change-password/", ChangePasswordView.as_view(), name="user-change-password"),
    path("auth/forgot-password/", ForgotPasswordView.as_view(), name="auth-forgot-password"),
    path("auth/verify-otp/", VerifyOTPView.as_view(), name="auth-verify-otp"),
    path("auth/reset-password/", ResetPasswordView.as_view(), name="auth-reset-password"),
]
