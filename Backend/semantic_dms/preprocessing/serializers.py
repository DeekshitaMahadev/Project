from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Document, Department, MismatchFlag, UserProfile


# =========================
# DEPARTMENT
# =========================

class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ['id', 'name']


# =========================
# USER PROFILE
# =========================

class UserProfileSerializer(serializers.ModelSerializer):
    department = serializers.StringRelatedField()

    class Meta:
        model = UserProfile
        fields = ['department']


# =========================
# USER
# =========================

class UserSerializer(serializers.ModelSerializer):
    userprofile = UserProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'userprofile']


# =========================
# MISMATCH FLAG
# =========================

class MismatchFlagSerializer(serializers.ModelSerializer):
    uploaded_department = serializers.StringRelatedField()
    predicted_department = serializers.StringRelatedField()
    document_name = serializers.CharField(source='document.name', read_only=True)

    class Meta:
        model = MismatchFlag
        fields = [
            'id',
            'document',
            'document_name',
            'uploaded_department',
            'predicted_department',
            'confidence',
            'status',
            'created_at',
        ]
        read_only_fields = [
            'document',
            'uploaded_department',
            'predicted_department',
            'confidence',
            'status',
            'created_at',
        ]


# =========================
# DOCUMENT
# =========================

class DocumentSerializer(serializers.ModelSerializer):
    # Upload-only field (used by view, not stored directly)
    file = serializers.FileField(write_only=True, required=False)

    user = UserSerializer(read_only=True)
    mismatch_flag = MismatchFlagSerializer(read_only=True)

    # 🔹 NEW: expose classification results
    classified_department = serializers.SerializerMethodField()
    classification_confidence = serializers.SerializerMethodField()

    class Meta:
        model = Document
        fields = [
            'id',
            'user',
            'name',
            'language',

            # 🔹 classification info
            'classified_department',
            'classification_confidence',

            'summary',
            'translation',  # Add translation field
            'created_at',

            'file',           # upload only
            'mismatch_flag',  # flag if exists
        ]

        read_only_fields = [
            'id',
            'user',
            'name',
            'language',
            'classified_department',
            'classification_confidence',
            'summary',
            'translation',  # Add translation as read-only
            'created_at',
            'mismatch_flag',
        ]

    # -------------------------
    # Helpers
    # -------------------------

    def get_classified_department(self, obj):
        if obj.classified_department:
            return obj.classified_department.name
        return None

    def get_classification_confidence(self, obj):
        if obj.classification_confidence is None:
            return None
        # return percentage for frontend clarity
        return round(obj.classification_confidence * 100, 2)
