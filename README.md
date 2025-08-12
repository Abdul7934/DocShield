# DocuShield - Intelligent Document Fraud Detection System

DocuShield is an AI-powered fraud detection platform that verifies the authenticity of documents such as ID cards, invoices, certificates, and contracts by combining image processing, OCR (Optical Character Recognition), and NLP-based semantic analysis.

## 🚀 Features

### Core Functionality
- **Document Text Extraction**: Extract text from PDFs and images using Tesseract OCR
- **Text Analysis (NLP)**: Validate dates, detect fake keywords, extract names, find pattern inconsistencies
- **Image Forgery Detection**: Detect blurry edits, copy-paste artifacts, font/logo mismatches
- **Cross-Verification**: Match extracted data with trusted databases
- **Fraud Likelihood Scoring**: Generate confidence scores with color-coded risk indicators
- **Real-time Webcam Scanning**: Capture and analyze documents using your camera

### User Management & Security
- **User Registration & Authentication**: Secure signup/login system with password validation
- **User Profiles**: View account information, change passwords, track activity
- **Role-based Access**: Admin and regular user roles with appropriate permissions
- **Session Management**: Secure session handling with automatic logout
- **Comprehensive Logging**: Detailed audit trails for all user actions and system events

### Enhanced Features
- **Analysis History**: View and manage your document analysis history
- **PDF Report Generation**: Download detailed analysis reports in PDF format
- **File Validation**: Strict MIME type and content validation for security
- **Cloud Storage Support**: Optional AWS S3 integration for file storage
- **API Endpoints**: RESTful API for programmatic access
- **Responsive UI**: Modern, mobile-friendly web interface

## 🛠 Tech Stack

### Core Technologies
- **Python 3.11+**: Primary programming language
- **Flask**: Web framework for the dashboard
- **FastAPI**: Modern API framework for REST endpoints
- **SQLAlchemy**: Database ORM with SQLite/PostgreSQL support
- **SQLite**: Default database (PostgreSQL optional)

### Document Processing
- **Tesseract OCR**: Text extraction from images and PDFs
- **PyPDF2**: PDF processing and text extraction
- **Pillow**: Image processing and validation
- **OpenCV** (optional): Advanced image forensics
- **spaCy** (optional): Advanced NLP capabilities

### Machine Learning & Analysis
- **scikit-learn** (optional): ML-based tamper detection
- **NumPy**: Numerical computations
- **NLTK** (optional): Natural language processing

### Security & Validation
- **Werkzeug**: Password hashing and security utilities
- **Custom validation**: Email, password strength, username validation
- **File sanitization**: Secure filename handling

### Deployment & DevOps
- **Docker**: Containerization support
- **Make**: Build automation and task management
- **Comprehensive logging**: Centralized logging system

## 📋 Prerequisites

### Required
- Python 3.11 or higher
- Tesseract OCR engine
- Virtual environment (recommended)

### Optional (for enhanced features)
- OpenCV for advanced image forensics
- spaCy for advanced NLP
- scikit-learn for ML tamper detection
- PostgreSQL for production database
- AWS S3 for cloud storage

## 🚀 Quick Start

### 1. Clone and Setup
```bash
git clone <repository-url>
cd DocShield
make setup
```

### 2. Create Admin User
```bash
make admin-user
```

### 3. Run the Application
```bash
# Run web interface only
make run-web

# Run API server only
make run-api

# Run both (development)
make dev
```

### 4. Access the Application
- **Web Interface**: http://localhost:5000
- **API Documentation**: http://localhost:8000/docs
- **API Health Check**: http://localhost:8000/health

## 📖 Usage Guide

### Web Interface

1. **Sign Up/Login**: Create an account or sign in with existing credentials
2. **Upload Document**: Use the file upload form or camera scan feature
3. **View Results**: See detailed analysis with risk scores and explanations
4. **Download Reports**: Generate and download PDF reports
5. **View History**: Access your analysis history and previous reports

### API Usage

```bash
# Health check
curl http://localhost:8000/health

# Analyze text
curl -X POST "http://localhost:8000/analyze-text" \
     -H "Content-Type: application/json" \
     -d '{"text": "Sample document text"}'

# Analyze file
curl -X POST "http://localhost:8000/analyze-file" \
     -F "file=@document.pdf"
```

## 🔧 Configuration

### Environment Variables

```bash
# Database
DATABASE_URL=sqlite:///docushield.db  # Default
# DATABASE_URL=postgresql+psycopg2://user:pass@host:5432/dbname  # PostgreSQL

# AWS S3 (optional)
S3_BUCKET=your-bucket-name
AWS_REGION=us-east-1
S3_PREFIX=docushield/

# Admin credentials (for initial setup)
ADMIN_USERNAME=admin
ADMIN_PASSWORD=secure_password
```

### Optional Features Setup

```bash
# Enable OpenCV for advanced image forensics
pip install opencv-python

# Enable spaCy for advanced NLP
pip install spacy
python scripts/download_models.py

# Enable scikit-learn for ML tamper detection
pip install scikit-learn

# Switch to PostgreSQL
pip install psycopg2-binary
export DATABASE_URL=postgresql+psycopg2://user:pass@host:5432/dbname
```

## 📁 Project Structure

```
DocShield/
├── app/                    # Main Flask application
│   ├── models/            # Database models
│   ├── repositories/      # Data access layer
│   ├── services/          # Business logic services
│   ├── routes/            # Web routes
│   ├── templates/         # HTML templates
│   ├── static/            # CSS, JS, images
│   ├── utils/             # Utility functions
│   └── pipeline/          # Analysis pipeline
├── api/                   # FastAPI application
├── scripts/               # Utility scripts
├── tests/                 # Test suite
├── logs/                  # Application logs
├── uploads/               # File uploads
├── reports/               # Generated reports
└── requirements.txt       # Python dependencies
```

## 🧪 Testing

```bash
# Run all tests
make test

# Run specific test file
pytest tests/test_smoke.py -v

# Check code quality
make lint
make format
```

## 📊 Logging

The application includes comprehensive logging:

- **User Actions**: Login, logout, file uploads, analysis requests
- **Security Events**: Failed login attempts, unauthorized access
- **Analysis Events**: Document processing, errors, results
- **System Events**: Application startup, configuration changes

View logs:
```bash
make logs
```

## 🔒 Security Features

- **Password Hashing**: Secure password storage using Werkzeug
- **Session Management**: Secure session handling with automatic cleanup
- **Input Validation**: Comprehensive validation for all user inputs
- **File Validation**: MIME type and content validation
- **Access Control**: Role-based permissions and authorization
- **Audit Logging**: Complete audit trail for compliance

## 🚀 Deployment

### Docker Deployment
```bash
# Build image
docker build -t docushield .

# Run container
docker run -p 5000:5000 -p 8000:8000 docushield
```

### Production Setup
1. Use PostgreSQL for database
2. Configure AWS S3 for file storage
3. Set up proper logging and monitoring
4. Configure HTTPS and security headers
5. Set up backup and recovery procedures

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run the test suite
6. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Check the documentation
- Review the logs for error details
- Open an issue on GitHub

## 🔄 Changelog

### v2.0.0 - Enhanced User Management
- Added user registration and authentication
- Implemented user profiles and password management
- Added comprehensive logging system
- Enhanced security with input validation
- Improved UI with modern design
- Added analysis history and report management

### v1.0.0 - Initial Release
- Basic document fraud detection
- OCR and NLP analysis
- Web interface and API
- Docker support # DocShield
