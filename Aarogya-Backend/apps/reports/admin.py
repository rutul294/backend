from django.contrib import admin
from .models import Report


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "report_type", "original_filename", "created_at")
    list_filter = ("report_type", "created_at")
    search_fields = ("original_filename", "report_type", "user__email", "user__phone")