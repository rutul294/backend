from typing import Any, Optional

from rest_framework.response import Response
from rest_framework import status as drf_status


def success_response(message: str = "", data: Optional[dict[str, Any]] = None, status: int = drf_status.HTTP_200_OK) -> Response:
    return Response(
        {
            "success": True,
            "message": message,
            "data": data or {},
        },
        status=status,
    )


def error_response(message: str = "", data: Optional[dict[str, Any]] = None, status: int = drf_status.HTTP_400_BAD_REQUEST) -> Response:
    return Response(
        {
            "success": False,
            "message": message,
            "data": data or {},
        },
        status=status,
    )
