from django.urls import path
from .views import (
    CustomAuthToken,
    upload_document_view,
    summarize_view,
    translate_view,
    my_documents_view,
    single_document_view,
    document_content_view,
    user_profile_view,
    dashboard_stats_view,
)

urlpatterns = [
    path('auth/login/', CustomAuthToken.as_view(), name='auth-token'),
    path('documents/upload/', upload_document_view, name='document-upload'),
    path('documents/my-documents/', my_documents_view, name='my-documents'),
    path('documents/<int:document_id>/', single_document_view, name='single-document'),
    path('documents/<int:document_id>/content/', document_content_view, name='document-content'),
    path('users/profile/', user_profile_view, name='user-profile'),
    path('dashboard/stats/', dashboard_stats_view, name='dashboard-stats'),
    path('documents/summarize/', summarize_view, name='document-summarize'),
    path('documents/translate/', translate_view, name='document-translate'),
]
