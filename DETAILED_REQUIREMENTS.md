# 📚 قائمة المكتبات والمتطلبات التفصيلية

## 1️⃣ Python Backend Dependencies (requirements.txt)

```
# 🌐 WEB FRAMEWORK
fastapi==0.104+           # FastAPI framework (Latest stable)
uvicorn[standard]         # ASGI server with WebSocket support
gunicorn==21.2+           # WSGI/ASGI server for production

# 📊 DATA PROCESSING & ANALYSIS
pandas==2.1+              # Data manipulation and analysis
numpy==1.24+              # Numerical computing
scikit-learn==1.3+        # Machine learning library

# 🤖 MACHINE LEARNING
xgboost==2.0+             # Gradient boosting for classification/regression
joblib==1.3+              # Serialization of Python objects (model saving)

# 📄 DOCUMENT GENERATION
reportlab==4.0+           # PDF generation from Python
qrcode[pil]==7.4+         # QR code generation

# 🔌 HTTP & REQUESTS
requests==2.31+           # HTTP library for API calls

# 🗄️ DATABASE
sqlalchemy==2.0+          # ORM and database toolkit
psycopg2-binary==2.9+     # PostgreSQL adapter for Python

# ✅ DATA VALIDATION
pydantic==2.5+            # Data validation using Python type annotations
email-validator==2.1+     # Email address validation

# 🔐 AUTHENTICATION & SECURITY
python-jose[cryptography] # JWT (JSON Web Token) handling
passlib[bcrypt]==1.7+     # Password hashing library
bcrypt==4.1+              # Cryptographic library for password hashing
python-multipart==0.0.6   # Form data parsing

# 🧪 TESTING
pytest==7.4+              # Testing framework
```

### 📋 نسخ مفصلة

| المكتبة | الإصدار | الغرض |
|--------|--------|-------|
| FastAPI | 0.104+ | إطار عمل ويب حديث وسريع |
| Uvicorn | Latest | خادم ASGI مع WebSocket |
| Gunicorn | 21.2+ | خادم إنتاجي متوازي |
| Pandas | 2.1+ | معالجة البيانات الجدولية |
| NumPy | 1.24+ | عمليات حسابية متقدمة |
| Scikit-learn | 1.3+ | ML models (Logistic Regression, SVM, etc.) |
| XGBoost | 2.0+ | نماذج Gradient Boosting عالية الأداء |
| ReportLab | 4.0+ | إنشاء PDF احترافي |
| SQLAlchemy | 2.0+ | ORM قوي وآمن من SQL Injection |
| Psycopg2 | 2.9+ | محرك PostgreSQL الأساسي |
| Pydantic | 2.5+ | التحقق من البيانات والتسلسل |
| Pytest | 7.4+ | اختبار الوحدات والتكامل |

---

## 2️⃣ Streamlit Frontend Dependencies (requirements_streamlit.txt)

```
# 🎨 FRONTEND FRAMEWORK
streamlit==1.28+          # Interactive web app framework

# 📊 VISUALIZATION
plotly==5.17+             # Interactive charting library

# 📦 DATA HANDLING
pandas==2.1+              # Data manipulation
numpy==1.24+              # Numerical computing

# 🔌 HTTP
requests==2.31+           # API calls to backend
```

### 📊 استخدام المكتبات

| المكتبة | الاستخدام |
|--------|---------|
| Streamlit | واجهة المستخدم الرسومية السريعة |
| Plotly | الرسوم البيانية التفاعلية |
| Requests | الاتصال بـ API الخلفي |
| Pandas | معالجة البيانات المستقبلة من API |

---

## 3️⃣ External APIs & Keys Configuration

### 🔑 متغيرات البيئة المطلوبة

```bash
# 🗄️ DATABASE
DATABASE_URL=postgresql://postgres:password@localhost:5432/digitaltwin

# 🔐 AUTHENTICATION
SECRET_KEY=your-super-secret-key-min-64-characters
JWT_EXPIRE_MINUTES=10080  # 7 days

# 🔏 GOOGLE OAUTH
GOOGLE_CLIENT_ID=xxxx.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=GOCSPX-xxxx
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callback

# 🌐 FRONTEND
FRONTEND_BASE_URL=http://localhost:8501

# ⚡ CACHE
REDIS_URL=redis://localhost:6379/0

# 📚 COURSE PROVIDERS
COURSERA_API_KEY=your-coursera-api-key
UDEMY_RAPIDAPI_KEY=your-udemy-rapidapi-key
YOUTUBE_API_KEY=your-youtube-api-key

# 📧 EMAIL SERVICE
BREVO_API_KEY=your-brevo-api-key
BREVO_SENDER_EMAIL=noreply@yourdomain.com
```

### 📌 تفاصيل كل API

#### 🎓 Coursera API
```
Endpoint: https://api.coursera.org/api/courses.v1
Auth: Bearer Token
Rate Limit: 100 requests/minute
Data Available:
  - Course name
  - Description
  - Instructors
  - Duration
  - Skills covered
  - Certificate availability
```

#### 🎯 Udemy API (via RapidAPI)
```
Endpoint: https://rapidapi.com/udemy-api
Auth: RapidAPI Key
Rate Limit: Depends on subscription tier
Data Available:
  - Course title
  - Price
  - Rating
  - Duration
  - Instructor
  - Skills
```

#### 📹 YouTube API
```
Endpoint: https://www.googleapis.com/youtube/v3
Auth: API Key
Quota: 10,000 units/day
Usage Per Request: 1-100 units
Data Available:
  - Video title
  - Channel
  - View count
  - Likes
  - Duration
```

#### 📊 Kaggle API
```
Endpoint: https://www.kaggle.com/api
Auth: API Token (downloaded from profile)
Rate Limit: 50 requests/hour
Data Available:
  - Datasets
  - Competitions
  - Notebooks
  - Skills required
```

#### 🔐 Google OAuth 2.0
```
Grant Type: Authorization Code
Scopes:
  - openid
  - email
  - profile
Flow:
  1. User clicks "Login with Google"
  2. Redirects to Google consent screen
  3. Google redirects back with auth code
  4. Backend exchanges code for access token
  5. Create/Update user in database
  6. Issue JWT to frontend
```

---

## 4️⃣ Docker Images & Versions

### 🐳 Base Images

```dockerfile
# 🔷 API Container
FROM python:3.10-slim
# Lightweight Python image (~150MB)
# Includes: Python 3.10, pip, venv

# 📊 Streamlit Container
FROM python:3.10-slim
# Same base as API

# 🗄️ Database Container
FROM postgres:15-alpine
# PostgreSQL 15 on Alpine Linux (~30MB)
# Features:
#   - JSONB support
#   - Full-text search
#   - UUID generation
#   - ARRAY data types

# ⚡ Cache Container
FROM redis:7-alpine
# Redis 7.x on Alpine Linux (~15MB)
# Features:
#   - In-memory data structure store
#   - Session management
#   - Cache layer
#   - Pub/Sub capability
```

### 📋 Docker Compose Services

```yaml
Services:
  1. api (FastAPI Backend)
     - Image: Custom Dockerfile
     - Ports: 8000:8000
     - Depends: PostgreSQL, Redis
     - Volumes: embeddings/, reports/, cache/

  2. streamlit (Dashboard)
     - Image: Custom Dockerfile.streamlit
     - Ports: 8501:8501
     - Depends: api

  3. db (PostgreSQL)
     - Image: postgres:15-alpine
     - Ports: 5432:5432
     - Volume: postgres_data

  4. redis (Cache)
     - Image: redis:7-alpine
     - Ports: 6379:6379
     - Volume: redis_data
```

---

## 5️⃣ Python Packages Structure

### 🏗️ Backend Structure
```
backend/
├── api/
│   ├── main.py              # FastAPI application entry
│   ├── config/
│   │   ├── env.py          # Environment variables loader
│   │   └── input_options.py # Form field options
│   ├── db/
│   │   ├── database.py     # SQLAlchemy setup
│   │   ├── models.py       # Database models
│   │   └── crud.py         # CRUD operations
│   ├── models/
│   │   ├── student_form_model.py  # Pydantic form schema
│   │   └── response_models.py     # API response schemas
│   ├── routers/
│   │   ├── auth.py         # /auth/* endpoints
│   │   ├── students.py     # /student/* endpoints
│   │   ├── twins.py        # /digital_twin/* endpoints
│   │   ├── recommendations.py     # /recommendations/* endpoints
│   │   └── reports.py      # /reports/* endpoints
│   ├── dependencies/
│   │   ├── auth.py         # JWT dependency
│   │   └── db.py           # Database session dependency
│   └── dt_pipeline/
│       ├── student_pipeline.py    # Main processing pipeline
│       └── calibration.py         # Model calibration
└── utils/
    ├── storage.py          # File management
    ├── pdf_wrapper.py      # PDF generation wrapper
    └── profile_normalizer.py       # Data normalization

ai/
├── providers/              # External API integrations
│   ├── __init__.py
│   ├── coursera_provider.py
│   ├── udemy_provider.py
│   ├── edx_provider.py
│   ├── kaggle_provider.py
│   └── youtube_provider.py
├── recommendations/        # Recommendation engines
│   ├── career_dna_report.py
│   ├── course_recommender_v2.py
│   ├── job_recommender_v3.py
│   ├── roadmap_generator.py
│   └── api_integrations.py
├── models/                 # Saved ML models
│   ├── feature_importance.csv
│   ├── features_all.csv
│   └── *.joblib (models)
├── embeddings/            # Vector indices
│   ├── course_index.faiss
│   └── job_index.faiss
└── skill_gap_profiles/    # Analysis results
    ├── student_profiles.json
    ├── summary_statistics.json
    └── top_missing_skills.csv

utils/
├── pdf_enhanced.py               # Enhanced PDF generation
├── performance_optimizer.py      # Performance tuning
├── skill_gap_ai.py              # Skill gap analysis
├── skill_parser.py              # NLP skill extraction
└── vector_search_global.py      # FAISS search wrapper

security/
├── oauth_security.py            # Google OAuth
├── password_security.py         # Bcrypt hashing
├── session_security.py          # JWT handling
├── input_validation.py          # Pydantic validators
├── rate_limiter.py             # Rate limiting
└── email_verification_security.py

frontend/
├── dashboard/                   # Streamlit app
│   ├── app.py               # Entry point
│   ├── auth_client.py       # Auth handling
│   ├── theme.py             # UI theming
│   └── pages/
│       ├── 1_Form.py        # Form page
│       ├── 2_Results.py     # Results page
│       ├── 3_Roadmap.py     # Roadmap page
│       └── 4_Download_PDF.py
└── mvc/                         # ASP.NET MVC
    └── DigitalTwinMVC/

data/
├── datasets/
│   ├── digital_twin_courses_1500_cleaned.csv
│   ├── digital_twin_students_1500_FINAL_CLEANED.csv
│   └── egypt_jobs_full_1500_cleaned.csv
├── student_inputs/  # User-submitted data
├── student_results/ # Generated twin data
└── .gitignore
```

---

## 6️⃣ Version Matrix for Compatibility

### ✅ Tested Combinations

```
Python 3.10
├─ FastAPI 0.104 + Uvicorn 0.24
├─ Pandas 2.1 + NumPy 1.24
├─ SQLAlchemy 2.0 + Psycopg2 2.9
├─ Pydantic 2.5
├─ XGBoost 2.0 + Scikit-learn 1.3
├─ ReportLab 4.0
├─ Streamlit 1.28 + Plotly 5.17
└─ PostgreSQL 15 + Redis 7

Operating System Support:
├─ Windows 10/11 ✅
├─ Linux (Ubuntu 20.04+) ✅
├─ macOS (Intel/M1) ✅
└─ Docker (All platforms) ✅
```

---

## 7️⃣ Performance Specifications

### 🚀 Optimizations Implemented

```
Database:
├─ Connection pooling: 2-10 connections
├─ Query caching: 1 hour TTL
├─ Index optimization: B-tree on user_id, student_id
└─ Batch operations: 100 records/batch

Cache (Redis):
├─ Session TTL: 7 days
├─ Digital Twin TTL: 24 hours
├─ API response TTL: 1 hour
└─ Hot data: Kept indefinitely

API Performance:
├─ Gunicorn workers: 4 (2 * CPU cores)
├─ Worker timeout: 120 seconds
├─ Keep-alive: 5 seconds
└─ Max request size: 100 MB

Frontend (Streamlit):
├─ Cache: @st.cache_data (TTL: 60s)
├─ Lazy loading: Pages loaded on demand
├─ Chart rendering: Plotly (client-side)
└─ Session state: Streamlit session

Vector Search (FAISS):
├─ Index type: IndexFlatL2
├─ Dimension: 384 (sentence-transformers)
├─ Search time: < 500ms
└─ Memory: ~1GB for 10K vectors
```

---

## 8️⃣ Maintenance & Updates

### 📦 Package Management

```bash
# Check outdated packages
pip list --outdated

# Update all packages
pip install --upgrade --upgrade-strategy eager -r requirements.txt

# Security audit
pip-audit
bandit -r backend/ -ll

# Dependency tree
pipdeptree

# Lock dependencies
pip freeze > requirements-lock.txt
```

### 🔄 Version Update Strategy

```
1. Test in development environment first
2. Run full test suite (pytest)
3. Update docker-compose images
4. Rebuild containers
5. Monitor logs for 24 hours
6. Tag release in Git
7. Document breaking changes
```

---

## 9️⃣ Troubleshooting Common Issues

### ❌ ImportError: No module named 'xxx'

**Solution:**
```bash
# Reinstall dependencies
pip install -r requirements.txt

# Or for Streamlit
pip install -r requirements_streamlit.txt

# Verify installation
python -c "import xxx; print(xxx.__version__)"
```

### ❌ Connection refused: postgresql

**Solution:**
```bash
# Check PostgreSQL container
docker ps | grep postgres

# Check logs
docker logs digital-twin-db

# Verify connection string
echo $DATABASE_URL
```

### ❌ CORS Error from Frontend

**Solution:**
- Check CORS middleware in FastAPI
- Verify FRONTEND_BASE_URL in .env
- Check browser console for actual error

### ❌ Out of Memory (Redis/PostgreSQL)

**Solution:**
```bash
# Monitor resource usage
docker stats

# Increase container memory limits
# In docker-compose.yml:
services:
  redis:
    deploy:
      resources:
        limits:
          memory: 2G
```

---

## 🔟 Backup & Disaster Recovery

### 📋 Backup Strategy

```bash
# PostgreSQL backup
pg_dump -U postgres digitaltwin > backup.sql

# Docker named volume backup
docker run --rm -v postgres_data:/data -v $(pwd):/backup \
  alpine tar czf /backup/postgres_data.tar.gz -C /data .

# Redis persistence
# Already enabled with: redis-server --appendonly yes

# Application data backup
tar -czf app_data_backup.tar.gz \
  ai/embeddings/ \
  reports/pdf_reports/ \
  data/
```

### ♻️ Recovery Process

```bash
# Restore PostgreSQL
psql -U postgres < backup.sql

# Restore Redis data
redis-cli SHUTDOWN
# Copy dump.rdb from backup
redis-server

# Restart containers
docker-compose up -d
```

---

*آخر تحديث: مايو 2026*
*نسخة المتطلبات: 2.1*
