from datetime import timedelta
import random

from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken

from apps.common.response import success_response, error_response
from apps.common.email import send_otp_email

from .models import User, PasswordResetOTP
from .serializers import (
    UserSerializer,
    RegisterSerializer,
    LoginSerializer,
    ProfileUpdateSerializer,
    ChangePasswordSerializer,
    ForgotPasswordSerializer,
    VerifyOTPSerializer,
    ResetPasswordSerializer,
)


class RegisterView(APIView):
    
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            data = UserSerializer(user).data
            return success_response("User registered successfully.", data, status=status.HTTP_201_CREATED)
        return error_response("Validation error", serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            tokens = serializer.save()
            user = serializer.validated_data["user"]
            data = {
                "tokens": tokens,
                "user": UserSerializer(user).data,
            }
            return success_response("Login successful.", data)
        return error_response("Invalid credentials", serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    def post(self, request):
        try:
            refresh_token = request.data.get("refresh")
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            else:
                # Logout from all sessions for this user
                tokens = OutstandingToken.objects.filter(user=request.user)
                for t in tokens:
                    BlacklistedToken.objects.get_or_create(token=t)
        except Exception:
            return error_response("Failed to logout.", status=status.HTTP_400_BAD_REQUEST)

        return success_response("Logged out successfully.")


class MeView(APIView):
    def get(self, request):
        data = UserSerializer(request.user).data
        return success_response("User profile fetched successfully.", data)


class UpdateProfileView(APIView):
    def put(self, request):
        user = request.user
        serializer = ProfileUpdateSerializer(instance=user, data=request.data, partial=False)
        if serializer.is_valid():
            user = serializer.save()
            data = UserSerializer(user).data
            return success_response("Profile updated successfully.", data)
        return error_response("Validation error", serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request):
        user = request.user
        serializer = ProfileUpdateSerializer(instance=user, data=request.data, partial=True)
        if serializer.is_valid():
            user = serializer.save()
            data = UserSerializer(user).data
            return success_response("Profile updated successfully.", data)
        return error_response("Validation error", serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ChangePasswordView(APIView):
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={"request": request})
        if serializer.is_valid():
            serializer.save()
            return success_response("Password changed successfully.")
        return error_response("Validation error", serializer.errors, status=status.HTTP_400_BAD_REQUEST)


def _generate_otp() -> str:
    return f"{random.randint(100000, 999999)}"


class ForgotPasswordView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response("Validation error", serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user = serializer.context["user"]
        otp = _generate_otp()
        now = timezone.now()
        PasswordResetOTP.objects.create(
            user=user,
            email=user.email,
            otp=otp,
            expires_at=now + timedelta(minutes=10),
        )
        send_otp_email(user.email, otp)
        return success_response("OTP sent to registered email address.")


class VerifyOTPView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = VerifyOTPSerializer(data=request.data)
        if serializer.is_valid():
            record: PasswordResetOTP = serializer.validated_data["record"]
            data = {"email": record.email, "otp": record.otp}
            return success_response("OTP is valid.", data)
        return error_response("Invalid or expired OTP.", serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ResetPasswordView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return success_response("Password reset successfully.")
        return error_response("Invalid or expired OTP.", serializer.errors, status=status.HTTP_400_BAD_REQUEST)

