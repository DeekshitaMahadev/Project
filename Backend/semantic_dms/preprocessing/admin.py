from django.contrib import admin
from .models import Document, UserProfile, MismatchFlag, Department


# =========================
# DEPARTMENT
# =========================

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)


# =========================
# DOCUMENT
# =========================

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "user",
        "language",
        "classified_department",
        "classification_confidence",
        "ocr_used",
        "page_count",
        "created_at",
    )

    list_filter = (
        "language",
        "classified_department",
        "ocr_used",
        "created_at",
    )

    search_fields = (
        "name",
        "user__username",
        "classified_department__name",
    )

    readonly_fields = (
        "created_at",
    )


# =========================
# USER PROFILE
# =========================

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "department")
    list_filter = ("department",)
    search_fields = ("user__username",)


# =========================
# MISMATCH FLAG
# =========================

@admin.register(MismatchFlag)
class MismatchFlagAdmin(admin.ModelAdmin):
    list_display = (
        "document",
        "uploaded_department",
        "predicted_department",
        "confidence",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "uploaded_department",
        "predicted_department",
    )

    search_fields = (
        "document__name",
        "document__user__username",
    )

    readonly_fields = (
        "created_at",
    )
