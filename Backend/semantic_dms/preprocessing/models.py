from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


# =========================
# DEPARTMENT
# =========================

class Department(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


# =========================
# DOCUMENT
# =========================

class Document(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)

    # Stored text
    raw_text = models.TextField()
    clean_text = models.TextField()

    # Metadata
    language = models.CharField(max_length=10)

    # 🔹 Semantic classification (PERSISTED)
    classified_department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="classified_documents"
    )
    classification_confidence = models.FloatField(
        null=True,
        blank=True
    )

    # 🔹 OCR + extraction metadata (IMPORTANT)
    ocr_used = models.BooleanField(default=False)
    page_count = models.IntegerField(default=0)

    # NLP outputs
    summary = models.TextField(blank=True, null=True)
    translation = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} (User: {self.user.username})"


# =========================
# MISMATCH FLAG
# =========================

class MismatchFlag(models.Model):
    # Link directly to the document that was flagged
    document = models.OneToOneField(
        Document,
        on_delete=models.CASCADE,
        related_name='mismatch_flag'
    )

    uploaded_department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        related_name='mismatches_uploaded'
    )

    predicted_department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        related_name='mismatches_predicted'
    )

    confidence = models.FloatField()

    STATUS_CHOICES = [
        ("open", "Open"),
        ("reviewed", "Reviewed")
    ]
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="open"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return (
            f"{self.document.name} "
            f"({self.uploaded_department} → {self.predicted_department})"
        )


# =========================
# USER PROFILE
# =========================

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    def __str__(self):
        return (
            f"{self.user.username} "
            f"({self.department.name if self.department else 'No Department'})"
        )


# =========================
# SIGNALS (AUTO SETUP)
# =========================

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """
    Automatically create a UserProfile when a new User is created.
    """
    if created:
        UserProfile.objects.create(user=instance)


@receiver(post_save, sender=Department)
def ensure_default_departments(sender, instance, created, **kwargs):
    """
    Placeholder signal to emphasize department-driven design.
    (Keeps file extensible; no runtime side effects.)
    """
    pass
