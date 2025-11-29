from typing import Any

from django.utils.translation import gettext_lazy as _
from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler


class ApplicationError(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = _("Something went wrong.")
    default_code = "application_error"


def custom_exception_handler(exc: Exception, context: dict) -> Response:
    response = drf_exception_handler(exc, context)

    if response is not None:
        data: dict[str, Any] = {
            "success": False,
            "message": " ".join(response.data.get("detail", "").split()) if isinstance(response.data, dict) else "Error",
            "data": {},
        }
        # For validation errors, DRF gives a dict of field errors
        if isinstance(response.data, dict) and "detail" not in response.data:
            data["message"] = "Validation error"
            data["data"] = response.data

        response.data = data
        return response

    # Non-DRF handled exception (500 etc.)
    return Response(
        {
            "success": False,
            "message": "Internal server error",
            "data": {},
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
