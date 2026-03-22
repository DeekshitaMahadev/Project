import os
import re
import tempfile
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken

from .models import Document, UserProfile, MismatchFlag, Department
from .serializers import DocumentSerializer
from .services.pipeline import preprocess_document
from .nlp.summarizer import summarize_text
from .nlp.translator import translate
# --- End of placeholder logic ---


from rest_framework.permissions import IsAuthenticated, AllowAny

def normalize_for_translation(text: str) -> str:
    if not text:
        return ""

    # preserve punctuation & casing
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


class CustomAuthToken(ObtainAuthToken):
    """Custom Authentication view to include username in the response."""
    authentication_classes = []
    permission_classes = [AllowAny]
    
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token, created = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'user_id': user.pk,
            'username': user.username
        })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def upload_document_view(request):
    """
    Handles document upload, processing, classification, and mismatch flagging.
    """
    if "file" not in request.FILES:
        return Response({"error": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST)

    user = request.user
    try:
        user_department = user.userprofile.department
        if not user_department:
            raise UserProfile.DoesNotExist
    except UserProfile.DoesNotExist:
        return Response({"error": "User profile or department not found"}, status=status.HTTP_400_BAD_REQUEST)

    uploaded_file = request.FILES['file']
    custom_title = request.data.get('title', '')  # Get user-provided title
    ext = os.path.splitext(uploaded_file.name)[1].lower()

    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
        for chunk in uploaded_file.chunks():
            tmp.write(chunk)
        temp_path = tmp.name
    
    try:
        # 1. Process the file using the pipeline
        result = preprocess_document(temp_path, user_department, user, custom_title)

        # 2. Get the created document
        document = Document.objects.get(id=result["document_id"])
        
        serializer = DocumentSerializer(document)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        import traceback
        print(f"Upload error: {str(e)}")
        print(f"Traceback: {traceback.format_exc()}")
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    finally:
        os.remove(temp_path)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def summarize_view(request):
    document_id = request.query_params.get("document_id")
    if not document_id:
        return Response({"error": "document_id query parameter is required"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        doc = Document.objects.get(id=document_id, user=request.user)
    except Document.DoesNotExist:
        return Response({"error": "Document not found or access denied"}, status=status.HTTP_404_NOT_FOUND)

    if not doc.clean_text or len(doc.clean_text.strip().split()) < 40:
        return Response({"document_id": doc.id, "summary": doc.clean_text})

    if doc.summary:
        return Response({"document_id": doc.id, "summary": doc.summary, "cached": True})

    # For Malayalam documents, use translation for summarization
    text_to_summarize = doc.clean_text
    if doc.language == 'ml':
        if doc.translation and doc.translation.strip():
            text_to_summarize = doc.translation
        else:
            # Generate translation first
            translated = translate(normalize_for_translation(doc.raw_text), doc.language)
            doc.translation = translated
            doc.save()
            text_to_summarize = translated

    summary = summarize_text(text_to_summarize)
    doc.summary = summary
    doc.save()

    return Response({"document_id": doc.id, "summary": summary, "cached": False})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def translate_view(request):
    document_id = request.query_params.get("document_id")
    if not document_id:
        return Response(
            {"error": "document_id query parameter is required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        doc = Document.objects.get(id=document_id, user=request.user)
    except Document.DoesNotExist:
        return Response(
            {"error": "Document not found or access denied"},
            status=status.HTTP_404_NOT_FOUND
        )

    # Check if translation is already cached
    if doc.translation and doc.translation.strip():
        return Response({
            "document_id": doc.id,
            "translation": doc.translation,
            "cached": True
        })

    # Generate new translation
    translated = translate(
        normalize_for_translation(doc.raw_text),
        doc.language
    )

    # Cache the translation
    doc.translation = translated
    doc.save()

    return Response({
        "document_id": doc.id,
        "translation": translated,
        "cached": False
    })



@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_documents_view(request):
    docs = Document.objects.filter(user=request.user).order_by('-created_at')
    serializer = DocumentSerializer(docs, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def single_document_view(request, document_id):
    try:
        doc = Document.objects.get(id=document_id, user=request.user)
    except Document.DoesNotExist:
        return Response({"error": "Document not found or access denied"}, status=status.HTTP_404_NOT_FOUND)
    
    serializer = DocumentSerializer(doc)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def document_content_view(request, document_id):
    try:
        doc = Document.objects.get(id=document_id, user=request.user)
    except Document.DoesNotExist:
        return Response({"error": "Document not found or access denied"}, status=status.HTTP_404_NOT_FOUND)
    
    return Response({
        "document_id": doc.id,
        "name": doc.name,
        "clean_text": doc.clean_text,
        "raw_text": doc.raw_text,
        "language": doc.language,
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_profile_view(request):
    user = request.user
    try:
        profile = user.userprofile
        department_name = profile.department.name if profile.department else "Unknown"
    except UserProfile.DoesNotExist:
        department_name = "Unknown"
    
    # Get user statistics
    user_docs = Document.objects.filter(user=user)
    total_docs = user_docs.count()
    


    
    # Fix: More comprehensive check for translations
    translated_docs = user_docs.filter(
        translation__isnull=False
    ).exclude(
        translation__exact=""
    ).exclude(
        translation__exact=" "
    ).exclude(
        translation__exact="None"
    ).count()

    
    misfiled_docs = user_docs.filter(mismatch_flag__isnull=False).count()
    
    # Calculate filing accuracy
    filing_accuracy = round(((total_docs - misfiled_docs) / total_docs * 100), 1) if total_docs > 0 else 100.0
    
    # Fix: Calculate average confidence from all documents
    from django.db.models import Avg
    avg_confidence = user_docs.filter(
        classification_confidence__isnull=False
    ).aggregate(avg_conf=Avg('classification_confidence'))['avg_conf']
    
    avg_confidence_percent = round(avg_confidence * 100, 1) if avg_confidence else 0.0
    
    return Response({
        "id": user.id,
        "username": user.username,
        "email": user.email or f"{user.username}@metrorail.gov",
        "department": department_name,
        "role": "Department Officer",  # Default role
        "status": "active",
        "date_joined": user.date_joined.strftime("%B %Y"),
        "stats": {
            "total_documents": total_docs,
            "translated_documents": translated_docs,
            "filing_accuracy": filing_accuracy,
            "pending_reviews": misfiled_docs,
            "avg_confidence": avg_confidence_percent,
        }
    })
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_stats_view(request):
    user = request.user
    user_docs = Document.objects.filter(user=user)
    
    # Get department distribution
    from django.db.models import Count
    dept_distribution = user_docs.values('classified_department__name').annotate(
        count=Count('id')
    ).order_by('-count')
    
    # Format department distribution
    distribution = []
    colors = ['bg-primary', 'bg-warning', 'bg-success', 'bg-accent', 'bg-muted-foreground']
    
    for i, dept in enumerate(dept_distribution[:5]):
        distribution.append({
            'dept': dept['classified_department__name'] or 'Unknown',
            'count': dept['count'],
            'color': colors[i] if i < len(colors) else 'bg-muted-foreground'
        })
    
    return Response({
        'department_distribution': distribution
    })