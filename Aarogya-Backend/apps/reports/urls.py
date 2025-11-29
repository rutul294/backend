from django.urls import path

from .views import ReportListCreateView, ReportDeleteView


urlpatterns = [
    path("reports/", ReportListCreateView.as_view(), name="reports-list-create"),
    path("reports/<int:report_id>/", ReportDeleteView.as_view(), name="reports-delete"),
]