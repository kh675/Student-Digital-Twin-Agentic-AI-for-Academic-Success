# 📊 الرسوم التخطيطية والمخططات المعمارية

## 🏛️ 1. معمارية النظام الشاملة

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        🌍 EXTERNAL SERVICES                             │
├─────────────────────────────────────────────────────────────────────────┤
│  Google OAuth │ Coursera API │ Udemy API │ edX API │ YouTube API │ Kaggle │
│ Brevo Email  │ Azure Storage│ Google Cloud Skills Boost                  │
└──────────────────────────────┬──────────────────────────────────────────┘
                                │
┌───────────────────────────────▼──────────────────────────────────────────┐
│                    🔐 API GATEWAY + AUTHENTICATION                       │
├──────────────────────────────────────────────────────────────────────────┤
│ ✓ JWT Token Management     │ ✓ OAuth 2.0 (Google)                       │
│ ✓ CORS Middleware          │ ✓ Rate Limiting                            │
│ ✓ Request Validation       │ ✓ Session Management                       │
└──────────────────────────────┬──────────────────────────────────────────┘
                                │
    ┌───────────────────────────┼───────────────────────────┐
    │                           │                           │
┌───▼─────────────────┐  ┌─────▼──────────────────┐  ┌────▼──────────────┐
│   FRONTEND #1       │  │   FRONTEND #2          │  │  FRONTEND #3      │
│ Streamlit Dashboard │  │ ASP.NET MVC Portal     │  │  Web Portal       │
│ ✓ Data Entry Form   │  │ ✓ Student Registration │  │ (Future)          │
│ ✓ Results Display   │  │ ✓ Profile Management   │  │                   │
│ ✓ Visualizations    │  │ ✓ Course Browse        │  │                   │
│ Port: 8501          │  │ Port: 5000             │  │                   │
└────────────────────┘  └────────────────────────┘  └───────────────────┘
                                │
    ┌───────────────────────────┼───────────────────────────┐
    │                           │                           │
┌───▼─────────────────────────────────────────────────────────────────┐
│          🔷 FASTAPI BACKEND (Main Processing Hub)                   │
├──────────────────────────────────────────────────────────────────────┤
│  Port: 8000 (Uvicorn/Gunicorn)                                       │
│                                                                       │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ 📝 ROUTERS & ENDPOINTS                                      │   │
│  ├─────────────────────────────────────────────────────────────┤   │
│  │ /auth/*              - Authentication routes               │   │
│  │ /student/*           - Student data management             │   │
│  │ /digital_twin/*      - Twin generation & retrieval         │   │
│  │ /input_options       - Form options (dataset-backed)       │   │
│  │ /recommendations/*   - Career & course recommendations     │   │
│  │ /roadmap/*           - Learning path generation            │   │
│  │ /reports/*           - PDF generation & download           │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                       │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ 🔄 DATA PROCESSING PIPELINE                                 │   │
│  ├─────────────────────────────────────────────────────────────┤   │
│  │ [Input Validation] → [Normalization] → [Analysis]          │   │
│  │ → [Skill Detection] → [ML Processing] → [Result Storage]   │   │
│  └─────────────────────────────────────────────────────────────┘   │
└──────────┬──────────────────────────────────────────────────────────┘
           │
    ┌──────┴──────────────────────────┬──────────────────────────┐
    │                                 │                          │
┌───▼──────────────────────┐  ┌──────▼────────────────┐  ┌─────▼──────────┐
│  🤖 AI & ML ENGINES      │  │  💾 DATA STORAGE      │  │  ⚡ CACHE      │
├────────────────────────────┤  ├──────────────────────┤  ├────────────────┤
│ • Career DNA Analysis    │  │ PostgreSQL 15        │  │ Redis 7 Alpine │
│ • Skill Gap Detection    │  │ ├─ Users             │  │                │
│ • Job Matching (V3)      │  │ ├─ StudentInput      │  │ • Sessions     │
│ • Course Recommender V2  │  │ ├─ StudentResult     │  │ • Cache        │
│ • Roadmap Generator      │  │ ├─ Recommendations   │  │ • Queues       │
│ • Career Path Scoring    │  │ └─ Digital Twin Data │  │                │
│                          │  │                      │  │ TTL: Dynamic   │
│ Models:                  │  │ Connection Pool:     │  │                │
│ • XGBoost               │  │ Min: 2, Max: 10      │  │ Port: 6379     │
│ • Scikit-learn          │  │                      │  │                │
│ • Custom TF Models      │  │ Backup: Automatic    │  │                │
│                          │  │ Port: 5432           │  │                │
└────────────────────────────┘  └──────────────────────┘  └────────────────┘

          │                           │                      │
          │                           │                      │
    ┌─────▼─────────────────────────▼──────────────────────▼──────┐
    │          📚 VECTOR SEARCH & EMBEDDINGS (FAISS)              │
    ├──────────────────────────────────────────────────────────────┤
    │ • Course Index (1500+ courses)                              │
    │ • Job Index (1500+ jobs)                                    │
    │ • Skill Embeddings                                          │
    │ • Semantic Matching                                         │
    │ • Fast Retrieval (< 500ms)                                  │
    └──────────────────────────────────────────────────────────────┘

          │
          │
    ┌─────▼──────────────────────────────────────────────────────┐
    │       📊 DATA & KNOWLEDGE REPOSITORIES                     │
    ├───────────────────────────────────────────────────────────────┤
    │ • CSV Data Files (1500+ records each)                       │
    │ • JSON Student Profiles                                     │
    │ • Calibration & Feature Importance Data                     │
    │ • Recommendation Models (Joblib)                            │
    │ • Generated PDF Reports                                     │
    └───────────────────────────────────────────────────────────────┘
```

---

## 🔀 2. مسار معالجة الطالب (Student Processing Flow)

```
START: Student Registration/Login
    │
    ▼
┌──────────────────────────┐
│ 1️⃣ AUTHENTICATION       │
│ ✓ Email/Password or     │
│ ✓ Google OAuth          │
│ ✓ Create JWT Token      │
└──────────┬───────────────┘
           │
           ▼
┌──────────────────────────┐
│ 2️⃣ FORM SUBMISSION      │
│ ✓ Academic Data         │
│ ✓ Skills (Technical)    │
│ ✓ Soft Skills           │
│ ✓ Career Preferences    │
│ ✓ Experience/Projects   │
│ ✓ Learning Availability │
└──────────┬───────────────┘
           │
           ▼
┌──────────────────────────┐
│ 3️⃣ DATA VALIDATION      │
│ ✓ Pydantic Models       │
│ ✓ Email Verification    │
│ ✓ Format Checking       │
│ ✓ Required Fields       │
└──────────┬───────────────┘
           │
           ▼
┌──────────────────────────┐
│ 4️⃣ DATA NORMALIZATION   │
│ ✓ Skill Aliases         │
│ ✓ Category Standardization
│ ✓ Date Parsing          │
│ ✓ Value Harmonization   │
└──────────┬───────────────┘
           │
           ▼
┌──────────────────────────┐
│ 5️⃣ DATABASE STORAGE     │
│ ✓ Save to PostgreSQL    │
│ ✓ Create StudentInput   │
│ ✓ Generate Student ID   │
└──────────┬───────────────┘
           │
           ▼
┌──────────────────────────┐
│ 6️⃣ PIPELINE EXECUTION   │
│ ✓ Load ML Models        │
│ ✓ Skill Gap Detection   │
│ ✓ Career Path Analysis  │
│ ✓ Probability Scoring   │
└──────────┬───────────────┘
           │
           ▼
┌──────────────────────────┐
│ 7️⃣ AI ANALYSIS         │
├──────────────────────────┤
│ Career DNA Report:       │
│ • Best Fit Career       │
│ • Career Probabilities  │
│ • Recommended Roles     │
│ • Target Companies      │
│                         │
│ Skill Analysis:         │
│ • Required Skills       │
│ • Current Coverage      │
│ • Missing Skills        │
│ • Priority Scoring      │
│ • Skill-to-Learn Order  │
└──────────┬───────────────┘
           │
           ▼
┌──────────────────────────┐
│ 8️⃣ PROVIDER QUERIES    │
│ Parallel Requests:      │
│ • Coursera API          │
│ • Udemy API             │
│ • edX API               │
│ • YouTube API           │
│ • Kaggle API            │
└──────────┬───────────────┘
           │
           ▼
┌──────────────────────────┐
│ 9️⃣ VECTOR SEARCH       │
│ ✓ FAISS Indexing        │
│ ✓ Skill Matching        │
│ ✓ Course Ranking        │
│ ✓ Job Matching          │
└──────────┬───────────────┘
           │
           ▼
┌──────────────────────────┐
│ 🔟 ROADMAP GENERATION   │
│ ✓ Phase Planning        │
│ ✓ Skill Sequencing      │
│ ✓ Course Suggestions    │
│ ✓ Project Ideas         │
│ ✓ Timeline Estimation   │
└──────────┬───────────────┘
           │
           ▼
┌──────────────────────────┐
│ 1️⃣1️⃣ RESULT COMPILATION │
│ Create Digital Twin:    │
│ • Metadata              │
│ • Career Data           │
│ • Skill Data            │
│ • Recommendations       │
│ • Roadmap               │
└──────────┬───────────────┘
           │
           ▼
┌──────────────────────────┐
│ 1️⃣2️⃣ PDF GENERATION    │
│ ✓ ReportLab            │
│ ✓ Matplotlib Charts    │
│ ✓ QR Codes             │
│ ✓ Professional Layout  │
└──────────┬───────────────┘
           │
           ▼
┌──────────────────────────┐
│ 1️⃣3️⃣ DATABASE SAVE     │
│ ✓ Save StudentResult   │
│ ✓ Store PDF Path       │
│ ✓ Cache in Redis       │
│ ✓ Update Timestamps    │
└──────────┬───────────────┘
           │
           ▼
┌──────────────────────────┐
│ 1️⃣4️⃣ DISPLAY RESULTS   │
│ Streamlit:             │
│ • Hero Section         │
│ • Metrics Display      │
│ • Charts (Plotly)      │
│ • Skills Panel         │
│ • Roadmap Timeline     │
│ • Course List          │
│ • Job Matches          │
└──────────┬───────────────┘
           │
           ▼
END: Results Ready for Student
```

---

## 🗂️ 3. هيكل قاعدة البيانات (Database Schema)

```
┌─────────────────────────────────────┐
│            Users Table              │
├─────────────────────────────────────┤
│ id (PK)                             │
│ email (UNIQUE)                      │
│ hashed_password                     │
│ full_name                           │
│ is_active (BOOLEAN)                 │
│ created_at (TIMESTAMP)              │
│ updated_at (TIMESTAMP)              │
│ oauth_provider (Google/Email)       │
│ oauth_id                            │
└────────────┬────────────────────────┘
             │ 1:N
             │
┌────────────▼────────────────────────┐
│      StudentInput Table             │
├─────────────────────────────────────┤
│ id (PK)                             │
│ student_id (FK→Users.id)            │
│ form_data (JSON)                    │
│ academic_level                      │
│ gpa                                 │
│ technical_skills (ARRAY)            │
│ soft_skills (ARRAY)                 │
│ career_preferences                  │
│ experience (TEXT)                   │
│ created_at (TIMESTAMP)              │
│ updated_at (TIMESTAMP)              │
└────────────┬────────────────────────┘
             │ 1:1
             │
┌────────────▼────────────────────────┐
│    StudentResult Table              │
├─────────────────────────────────────┤
│ id (PK)                             │
│ student_id (FK→Users.id)            │
│ digital_twin (JSON)                 │
│ ├─ best_track                       │
│ ├─ career_probabilities             │
│ ├─ recommended_jobs                 │
│ ├─ required_skills                  │
│ ├─ missing_skills                   │
│ ├─ skill_gaps                       │
│ └─ roadmap                          │
│ pdf_path                            │
│ generated_at (TIMESTAMP)            │
│ cache_key (Redis TTL)               │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│  EmailVerificationCode Table        │
├─────────────────────────────────────┤
│ id (PK)                             │
│ email                               │
│ code (UNIQUE)                       │
│ is_verified (BOOLEAN)               │
│ created_at (TIMESTAMP)              │
│ expires_at (TIMESTAMP)              │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│  PasswordResetToken Table           │
├─────────────────────────────────────┤
│ id (PK)                             │
│ user_id (FK→Users.id)               │
│ token                               │
│ used (BOOLEAN)                      │
│ created_at (TIMESTAMP)              │
│ expires_at (TIMESTAMP)              │
└─────────────────────────────────────┘
```

---

## 🔐 4. سير عملية الأمان (Security Flow)

```
REQUEST INCOMING
    │
    ▼
┌──────────────────────────────────┐
│ 1. CORS CHECK                    │
│    ✓ Origin Verification         │
│    ✓ Method Validation           │
└──────────┬───────────────────────┘
           │
           ▼
┌──────────────────────────────────┐
│ 2. RATE LIMITING                 │
│    ✓ IP-based Throttling         │
│    ✓ User-based Limits           │
└──────────┬───────────────────────┘
           │
           ▼
┌──────────────────────────────────┐
│ 3. AUTHENTICATION                │
│    ├─ JWT Token Extraction       │
│    ├─ Token Validation           │
│    ├─ Expiry Check               │
│    └─ Signature Verification     │
└──────────┬───────────────────────┘
           │
           ▼
┌──────────────────────────────────┐
│ 4. AUTHORIZATION                 │
│    ✓ User Role Check             │
│    ✓ Resource Permission         │
└──────────┬───────────────────────┘
           │
           ▼
┌──────────────────────────────────┐
│ 5. INPUT VALIDATION              │
│    ✓ Pydantic Type Check         │
│    ✓ Data Format Check           │
│    ✓ Length Validation           │
│    ✓ Regex Patterns              │
└──────────┬───────────────────────┘
           │
           ▼
┌──────────────────────────────────┐
│ 6. SQL INJECTION PREVENTION      │
│    ✓ Parameterized Queries       │
│    ✓ SQLAlchemy ORM              │
└──────────┬───────────────────────┘
           │
           ▼
┌──────────────────────────────────┐
│ 7. PROCESS REQUEST               │
│    ✓ Business Logic              │
│    ✓ Database Operations         │
└──────────┬───────────────────────┘
           │
           ▼
┌──────────────────────────────────┐
│ 8. RESPONSE SANITIZATION         │
│    ✓ Remove Sensitive Data       │
│    ✓ Escape Special Characters   │
│    ✓ Add Security Headers        │
└──────────┬───────────────────────┘
           │
           ▼
RESPONSE SENT (with JWT Token)
```

---

## 📦 5. Docker Composition Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      docker-compose                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────┐ │
│  │  api Container   │  │ streamlit Container│  │ db Container│ │
│  ├──────────────────┤  ├──────────────────┤  ├──────────────┤ │
│  │ FastAPI Server   │  │ Streamlit UI     │  │ PostgreSQL  │ │
│  │ Port: 8000       │  │ Port: 8501       │  │ Port: 5432  │ │
│  │ Image: Dockerfile│  │ Image: Dockerfile.│  │ Image: PG15 │ │
│  │                  │  │        streamlit │  │ Alpine      │ │
│  │ Depends on:      │  │ Depends on:      │  │             │ │
│  │ - db             │  │ - api            │  │ Volumes:    │ │
│  │ - redis          │  │                  │  │ postgres_   │ │
│  │                  │  │ Volumes:         │  │ data        │ │
│  │ Volumes:         │  │ (local mounted)  │  │             │ │
│  │ embeddings/      │  │                  │  │             │ │
│  │ reports/pdf_     │  │                  │  │             │ │
│  │ reports/         │  │                  │  │             │ │
│  │ cache/           │  │                  │  │             │ │
│  └──────────────────┘  └──────────────────┘  └──────────────┘ │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ redis Container                                          │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │ Redis Cache                                              │  │
│  │ Port: 6379                                               │  │
│  │ Image: redis:7-alpine                                    │  │
│  │ Volumes: redis_data                                      │  │
│  │ Command: redis-server --appendonly yes                   │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                  │
│  Network: bridge (docker-compose default)                      │
│  Restart: unless-stopped (all containers)                      │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔄 6. دورة استخراج البيانات من المصادر الخارجية

```
┌──────────────┐
│ Skill Query  │
│ (e.g., "ML") │
└───────┬──────┘
        │
        ▼
┌────────────────────────────────────────────────────────┐
│         PARALLEL API REQUESTS                          │
├────────────────────────────────────────────────────────┤
│                                                         │
│ ┌─────────────────────────────────────────────────┐  │
│ │ Coursera Provider                               │  │
│ ├─────────────────────────────────────────────────┤  │
│ │ • API Key: ${COURSERA_API_KEY}                 │  │
│ │ • Endpoint: /api/courses.v1                    │  │
│ │ • Fields: name, description, level, skills    │  │
│ │ • Limit: 10 courses                            │  │
│ │ • Timeout: 10s                                 │  │
│ │ • Returns: Structured course objects           │  │
│ └─────────────────────────────────────────────────┘  │
│                                                         │
│ ┌─────────────────────────────────────────────────┐  │
│ │ Udemy Provider                                  │  │
│ ├─────────────────────────────────────────────────┤  │
│ │ • API Key: ${UDEMY_RAPIDAPI_KEY}              │  │
│ │ • Via: RapidAPI Gateway                        │  │
│ │ • Search Query: Skill-based                    │  │
│ │ • Returns: Course cards with ratings           │  │
│ └─────────────────────────────────────────────────┘  │
│                                                         │
│ ┌─────────────────────────────────────────────────┐  │
│ │ edX Provider                                    │  │
│ ├─────────────────────────────────────────────────┤  │
│ │ • Public API (No key required)                 │  │
│ │ • Course Catalog Search                        │  │
│ │ • Free & Verified tracks                       │  │
│ └─────────────────────────────────────────────────┘  │
│                                                         │
│ ┌─────────────────────────────────────────────────┐  │
│ │ YouTube Provider                                │  │
│ ├─────────────────────────────────────────────────┤  │
│ │ • API Key: ${YOUTUBE_API_KEY}                  │  │
│ │ • Search: Learning playlists                   │  │
│ │ • Filter: High-view educational content        │  │
│ └─────────────────────────────────────────────────┘  │
│                                                         │
│ ┌─────────────────────────────────────────────────┐  │
│ │ Kaggle Provider                                 │  │
│ ├─────────────────────────────────────────────────┤  │
│ │ • Datasets & competitions                      │  │
│ │ • Notebook sharing                             │  │
│ │ • Skill-based challenges                       │  │
│ └─────────────────────────────────────────────────┘  │
│                                                         │
└────────────────────┬─────────────────────────────────┘
                     │
                     ▼
        ┌─────────────────────────────────┐
        │ RESPONSE AGGREGATION            │
        ├─────────────────────────────────┤
        │ • Merge all results             │
        │ • Remove duplicates             │
        │ • Standardize formats           │
        │ • Add metadata                  │
        └──────────────┬──────────────────┘
                       │
                       ▼
        ┌─────────────────────────────────┐
        │ VECTOR EMBEDDING                │
        ├─────────────────────────────────┤
        │ • Convert to embeddings         │
        │ • Build FAISS index             │
        │ • Store in vector database      │
        └──────────────┬──────────────────┘
                       │
                       ▼
        ┌─────────────────────────────────┐
        │ RANKING & FILTERING             │
        ├─────────────────────────────────┤
        │ • Score by relevance            │
        │ • Filter by level               │
        │ • Sort by rating                │
        │ • Apply cost filters            │
        └──────────────┬──────────────────┘
                       │
                       ▼
        ┌─────────────────────────────────┐
        │ FINAL RECOMMENDATIONS           │
        ├─────────────────────────────────┤
        │ Top-K Courses by provider       │
        │ with metadata & links           │
        └─────────────────────────────────┘
```

---

## 🎨 7. تدفق واجهة المستخدم (UI Flow)

```
┌─────────────────────────────────┐
│     ENTRY POINT                 │
│  (app.py - Streamlit)           │
└────────────┬────────────────────┘
             │
    ┌────────┴────────┐
    │ Is User Logged? │
    └────────┬────────┘
    ┌────────┴────────┐
    │                 │
    NO               YES
    │                 │
    ▼                 ▼
┌──────────────┐  ┌──────────────────────┐
│ LOGIN PAGE   │  │ DASHBOARD (app.py)   │
│ ✓ Login      │  │ ✓ Load Twin (cached) │
│ ✓ Register   │  │ ✓ 3 Main Tabs        │
│ ✓ OAuth      │  └────────┬─────────────┘
└──────────────┘           │
                   ┌───────┴──────────┬──────────────┐
                   │                  │              │
                   ▼                  ▼              ▼
            ┌──────────────┐   ┌──────────────┐  ┌────────────┐
            │ TAB 1: INPUT │   │ TAB 2: FORM  │  │ TAB 3: FAQ │
            │              │   │              │  └────────────┘
            │ ✓ New Form   │   │ Show Form    │
            │ ✓ Edit Form  │   │ (1_Form.py)  │
            │ ✓ View Info  │   │              │
            └──────────────┘   └────────┬─────┘
                                        │
                                        ▼
                              ┌─────────────────────┐
                              │ SUBMIT → PROCESSING │
                              │                     │
                              │ API Call with JWT   │
                              │ 🔄 Processing...    │
                              │                     │
                              │ Webhooks/Polling    │
                              │ Result Ready        │
                              └──────────┬──────────┘
                                        │
                    ┌───────────────────┼────────────────────┐
                    │                   │                    │
                    ▼                   ▼                    ▼
            ┌──────────────┐   ┌──────────────┐   ┌───────────────────┐
            │2_RESULTS.py  │   │3_ROADMAP.py  │   │4_DOWNLOAD_PDF.py  │
            │              │   │              │   │                   │
            │ TAB 1:       │   │ Interactive  │   │ Generate & Send   │
            │ Skills       │   │ Timeline     │   │ PDF Report        │
            │              │   │              │   │                   │
            │ TAB 2:       │   │ Phase cards  │   │ ReportLab PDF     │
            │ Career Data  │   │              │   │                   │
            │ (jobs)       │   │ Checkpoints  │   │ File stored in:   │
            │              │   │              │   │ reports/pdf_      │
            │ TAB 3:       │   │ Skill tags   │   │ reports/          │
            │ FAQ          │   │              │   │                   │
            │              │   │ Live updates │   │ Sharable link     │
            └──────────────┘   │ (WebSocket?) │   │                   │
                               └──────────────┘   └───────────────────┘
```

---

## 📊 8. Matrix التكنولوجيات × الميزات

```
                   │Authent│Database│Cache│ML │API │UI  │PDF │
                   ├───────┼────────┼─────┼───┼────┼────┼────┤
JWT/OAuth          │ ✅    │        │     │   │    │    │    │
PostgreSQL         │       │ ✅     │     │   │    │    │    │
Redis              │       │        │ ✅  │   │    │    │    │
XGBoost/Scikit     │       │        │     │✅ │    │    │    │
FastAPI            │ ✅    │ ✅     │ ✅  │✅ │ ✅ │    │    │
Streamlit          │ ✅    │        │     │   │    │ ✅ │    │
Plotly Charts      │       │        │     │   │    │ ✅ │    │
ReportLab/PDF      │       │        │     │   │    │    │ ✅ │
FAISS              │       │        │     │✅ │ ✅ │    │    │
Coursera API       │       │        │     │   │ ✅ │    │    │
Email/Brevo        │ ✅    │        │     │   │ ✅ │    │    │
Pandas/NumPy       │       │        │     │✅ │    │    │    │
SQLAlchemy         │       │ ✅     │     │   │    │    │    │
Google Cloud       │ ✅    │        │     │   │ ✅ │    │    │
Docker             │ ✅    │ ✅     │ ✅  │✅ │ ✅ │ ✅ │    │
```

---

*الرسوم التخطيطية توضيحية وقابلة للتحديث حسب التطورات المستقبلية للمشروع*
