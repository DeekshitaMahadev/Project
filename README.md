# Semantic Document Intelligence System

An enterprise-grade document management system with AI-powered classification, translation, and summarization capabilities built for Metro Rail Corporation.

## System Architecture

**Frontend**: React 18 + TypeScript + Vite  
**Backend**: Django 5.2 + Django REST Framework  
**Database**: SQLite  
**Authentication**: Token-based authentication  
**Styling**: Tailwind CSS + shadcn/ui components

## Core Features Implementation

### 1. Authentication System
- **Technology**: Django REST Framework Token Authentication
- **Implementation**: Custom `CustomAuthToken` view extending `ObtainAuthToken`
- **Frontend**: React Context (`AuthContext`) with localStorage persistence
- **Security**: CORS-enabled, token-based session management

### 2. Document Processing Pipeline
- **File Support**: PDF, DOCX, PNG, JPG, JPEG
- **Text Extraction**: 
  - PDF: Direct text extraction with OCR fallback
  - DOCX: Native text extraction
  - Images: OCR processing
- **Text Cleaning**: Automated preprocessing pipeline
- **Language Detection**: Automated language identification
- **Storage**: Raw text and cleaned text stored in database

### 3. Machine Learning Classification
- **Technology**: Sentence Transformers for embeddings
- **Model**: Pre-trained transformer models for semantic understanding
- **Implementation**: Department classification with confidence scores
- **Features**: Multi-department confidence ranking with visual indicators

### 4. Document Translation
- **Technology**: Integrated translation service
- **Caching**: Dual-layer caching (database + frontend Map)
- **Implementation**: Automatic Malayalam to English translation
- **Optimization**: Frontend checks document data before API calls

### 5. Document Summarization
- **Technology**: NLP-based text summarization
- **Caching**: Database persistence with frontend optimization
- **Implementation**: Intelligent text length validation (minimum 40 words)
- **Features**: AI-generated summaries with copy-to-clipboard functionality

### 6. Misfile Detection System
- **Algorithm**: Confidence threshold-based detection
- **Implementation**: Compares user department with predicted department
- **Database**: `MismatchFlag` model for tracking misfiles
- **UI**: Visual alerts with suggested department recommendations

### 7. User Interface Components

#### Dashboard
- **Real-time Statistics**: Document counts, translation status, misfile detection
- **Recent Activity**: Dynamic activity feed from database
- **Responsive Design**: Grid-based layout with enterprise styling

#### Document Management
- **Upload**: Drag-and-drop with custom title support
- **List View**: Sortable table with classification confidence indicators
- **Document Viewer**: Full content preview with metadata display
- **Actions**: Translate, summarize, and classification analysis

#### Profile Management
- **Real Data**: Dynamic user statistics from database
- **Metrics**: Filing accuracy, document counts, pending reviews
- **Security**: Read-only profile with admin-managed permissions

### 8. Performance Optimizations

#### Caching Strategy
- **Backend**: Database-level caching for translations and summaries
- **Frontend**: JavaScript Map-based caching for repeated requests
- **Implementation**: Three-tier cache checking (frontend → document data → API)

#### API Efficiency
- **Batch Operations**: Single API calls for document lists
- **Conditional Requests**: Check existing data before processing
- **Error Handling**: Comprehensive error management with user feedback

### 9. Database Schema
- **User Management**: Extended Django User model with UserProfile
- **Document Storage**: Comprehensive document metadata and content
- **Department System**: Hierarchical department classification
- **Audit Trail**: Mismatch flagging and status tracking

### 10. Security Implementation
- **Authentication**: Token-based with automatic session management
- **Authorization**: User-scoped data access with permission decorators
- **CORS**: Configured for cross-origin requests
- **Data Validation**: Input sanitization and type checking

## Technical Stack Summary

### Backend Technologies
- Django 5.2, Django REST Framework
- Sentence Transformers, TensorFlow
- OCR libraries, NLP processing tools
- SQLite database with ORM

### Frontend Technologies
- React 18, TypeScript, Vite
- Tailwind CSS, shadcn/ui components
- React Router, Context API
- Fetch API with custom error handling

### Development Features
- Hot reload development server
- TypeScript type safety
- Component-based architecture
- RESTful API design
- Responsive mobile-first design

## Installation & Setup

### Backend Setup
```bash
cd Backend/semantic_dms
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

### Frontend Setup
```bash
cd frontend/semantic-docs-hub
npm install
npm run dev
```

## System Capabilities
- ✅ Multi-format document processing
- ✅ Intelligent department classification
- ✅ Real-time translation and summarization
- ✅ Automated misfile detection
- ✅ Comprehensive user analytics
- ✅ Enterprise-grade UI/UX
- ✅ Scalable caching architecture
- ✅ Secure authentication system

## API Endpoints

### Authentication
- `POST /api/auth/login/` - User authentication

### Documents
- `GET /api/documents/my-documents/` - List user documents
- `POST /api/documents/upload/` - Upload document
- `GET /api/documents/{id}/` - Get document details
- `GET /api/documents/{id}/content/` - Get document content

### Processing
- `GET /api/documents/translate/?document_id={id}` - Translate document
- `GET /api/documents/summarize/?document_id={id}` - Summarize document

### User
- `GET /api/users/profile/` - Get user profile and statistics

## Project Structure

```
Integrated/
├── Backend/
│   └── semantic_dms/
│       ├── preprocessing/          # Main app
│       │   ├── models.py          # Database models
│       │   ├── views.py           # API endpoints
│       │   ├── serializers.py     # Data serialization
│       │   ├── services/          # Business logic
│       │   ├── ml/               # ML models
│       │   └── nlp/              # NLP processing
│       └── semantic_dms/          # Django settings
└── frontend/
    └── semantic-docs-hub/
        ├── src/
        │   ├── components/        # Reusable components
        │   ├── pages/            # Page components
        │   ├── contexts/         # React contexts
        │   ├── lib/              # API & utilities
        │   └── hooks/            # Custom hooks
        └── public/               # Static assets
```

## License

© 2024 Metro Rail Corporation. All rights reserved.  
Authorized Personnel Only.