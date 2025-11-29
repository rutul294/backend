from rest_framework import permissions, status
from rest_framework.views import APIView

from apps.common.response import success_response, error_response

from .models import Report
from .serializers import ReportSerializer


class ReportListCreateView(APIView):
    """
    POST /api/reports/      -> uploadReport
    GET  /api/reports/      -> getUserReports
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        # Return reports only for the logged-in user
        queryset = Report.objects.filter(user=request.user)
        serializer = ReportSerializer(queryset, many=True, context={"request": request})
        return success_response(
            message="Reports fetched successfully.",
            data=serializer.data,
        )

    def post(self, request):
        serializer = ReportSerializer(data=request.data, context={"request": request})
        if not serializer.is_valid():
            return error_response(
                "Validation error",
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Attach user to the report
        serializer.save(user=request.user)
        return success_response(
            message="Report uploaded successfully.",
            data=serializer.data,
            status=status.HTTP_201_CREATED,
        )


class ReportDeleteView(APIView):
    """
    DELETE /api/reports/<report_id>/ -> deleteReport
    """
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, report_id: int):
        try:
            report = Report.objects.get(id=report_id, user=request.user)
        except Report.DoesNotExist:
            return error_response(
                "Report not found.",
                status=status.HTTP_404_NOT_FOUND,
            )

        # Optionally delete the file from storage as well
        file_field = report.file
        report.delete()
        if file_field and file_field.name:
            file_field.storage.delete(file_field.name)

        return success_response("Report deleted successfully.")