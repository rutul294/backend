from rest_framework import serializers

from .models import Report


MAX_FILE_SIZE_MB = 10
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024
ALLOWED_CONTENT_TYPES = {
    "application/pdf",
    "image/jpeg",
    "image/png",
}
ALLOWED_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png"}


class ReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Report
        fields = [
            "id",
            "report_type",
            "notes",
            "file",
            "original_filename",
            "created_at",
        ]
        read_only_fields = ["id", "original_filename", "created_at"]

    def validate_file(self, value):
        # Validate size
        if value.size > MAX_FILE_SIZE_BYTES:
            raise serializers.ValidationError(
                f"File size must be <= {MAX_FILE_SIZE_MB} MB."
            )

        # Validate content type (MIME)
        content_type = getattr(value, "content_type", None)
        if content_type and content_type not in ALLOWED_CONTENT_TYPES:
            raise serializers.ValidationError(
                "Invalid file type. Only PDF, JPG, and PNG are allowed."
            )

        # Validate extension as a fallback
        name = value.name.lower()
        if not any(name.endswith(ext) for ext in ALLOWED_EXTENSIONS):
            raise serializers.ValidationError(
                "Invalid file extension. Only .pdf, .jpg, .jpeg, .png are allowed."
            )

        return value

    def create(self, validated_data):
        # Automatically set original_filename from uploaded file name
        uploaded_file = validated_data.get("file")
        if uploaded_file:
            validated_data["original_filename"] = uploaded_file.name
        return super().create(validated_data)