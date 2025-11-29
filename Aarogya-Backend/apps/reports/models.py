from django.db import models
from django.conf import settings


def report_upload_path(instance, filename: str) -> str:
    """
    Store uploaded reports under MEDIA_ROOT/reports/<user_id>/<filename>
    """
    return f"reports/{instance.user_id}/{filename}"


class Report(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reports",
    )
    report_type = models.CharField(max_length=255)
    notes = models.TextField(blank=True, null=True)
    file = models.FileField(upload_to=report_upload_path)
    original_filename = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.report_type} - {self.original_filename} ({self.user_id})"