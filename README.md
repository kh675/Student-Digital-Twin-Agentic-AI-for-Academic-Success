# 🎓 Student Digital Twin: Agentic AI for Academic Success

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python Version](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![.NET Version](https://img.shields.io/badge/.NET-6.0%2B-violet.svg)](https://dotnet.microsoft.com/)
[![Node.js Version](https://img.shields.io/badge/Node.js-16%2B-green.svg)](https://nodejs.org/)

An intelligent agentic AI platform designed to align students' academic journeys with high-success career paths. By analyzing academic profiles, grades, skills, interests, and availability, the platform constructs a dynamic **Student Digital Twin**. This twin evaluates skill gaps, predicts optimal career matches, maps custom learning roadmaps, and provides visual, interactive progression nodes.

---

## 🎯 System Overview & Motivation

In today's fast-evolving job market, students struggle to identify the precise skill gaps separating their academic curricula from industry-ready roles. The **Student Digital Twin** acts as an AI advisor that:
1. **Intakes Profiles:** Captures comprehensive academic background, interests, grades, and soft skills through modern web forms.
2. **Predicts Career Paths:** Employs machine learning to analyze compatibility with major tech job profiles.
3. **Constructs Digital Twins:** Identifies the precise learning gaps using vectorized course and role data.
4. **Maps Roadmaps:** Automatically synthesizes a 5-phase customized learning pathway populated with curated Coursera, Udemy, and YouTube resources.
5. **Visualizes Node Networks:** Integrates a React-based visual node network showing skills progression.

---

## 🚀 Key Features

*   **Dynamic Intake Forms:** Built on both a C# ASP.NET MVC Portal and a Streamlit Developer Dashboard with smart autocomplete powered by backend datasets.
*   **Intelligent Profile Normalizer:** Standardizes aliases (e.g., matching `js`, `javascript`, and `ES6` into a canonical skill representation) to prevent duplicates.
*   **ML Career Prediction Engine:** Utilizes a trained **XGBoost Classifier** paired with **PCA Dimension Reduction** to rank matching career tracks.
*   **Vector search-driven Recommendations:** Employs **Sentence-Transformers** and **FAISS Vector Search** to identify highly relevant courses and instructional videos.
*   **Interactive Node Networks:** Visualizes dependencies and progress using a standalone React/TypeScript Vite application.
*   **Enterprise PDF Reporting:** Compiles a professional, publication-ready PDF report featuring dynamic charts, skill coverage summaries, and quick-access QR codes.
*   **Comprehensive Security:** Integrated JWT tokens, password hashing, Google OAuth 2.0 social login, and robust rate limiting.

---

## 📊 Technologies Used

| Layer | Technologies | Description |
| :--- | :--- | :--- |
| **Backend API** | FastAPI, Uvicorn, SQLAlchemy, Pydantic | Python ASGI high-performance API service |
| **Student Portal** | ASP.NET MVC 6.0, C# | Student-facing authentication and intake forms |
| **Developer Dashboard** | Streamlit, Plotly, HTML5, CSS3 | Administrative reporting and system visualization |
| **Skill Visualizer** | React, Vite, TypeScript, D3/Network | Interactive skill progression node graph |
| **Database** | PostgreSQL, Redis, FAISS | Main relational data, caching, and vector indexing |
| **Machine Learning** | XGBoost, Scikit-learn, Pandas, NumPy | Career prediction model and data pipelines |
| **NLP & Vectors** | Sentence-Transformers (`all-MiniLM-L6-v2`) | Computing semantic embeddings for recommendations |
| **PDF Reporting** | ReportLab, Matplotlib, QR Code | Dynamic report compilation |

---

## 🏗️ System Architecture

```mermaid
graph TD
    subgraph Frontend
        MVC[ASP.NET MVC Student Portal]
        SL[Streamlit Developer Dashboard]
        NodeVis[React/TypeScript Skill Node Vis]
    end

    subgraph Backend Services
        API[FastAPI Gateway]
        ML[XGBoost Career Classifier]
        VecSearch[FAISS Embedding Indexer]
        PDF[ReportLab PDF Compiler]
    end

    subgraph Storage & Caching
        PG[(PostgreSQL Database)]
        RD[(Redis Cache)]
        CSV[(Cleaned CSV Datasets)]
    end

    MVC -->|HTTP API / JWT| API
    SL -->|HTTP API / JWT| API
    NodeVis -->|Embedded JavaScript| SL
    
    API -->|ORM| PG
    API -->|Session/Cache| RD
    API -->|Inference| ML
    API -->|Vector Similarity| VecSearch
    API -->|Compile| PDF
    
    ML -->|Loads Model| CSV
    VecSearch -->|Search Embeddings| CSV
```

---

## 🤖 AI Models & Architecture

### 1. XGBoost Career Classifier
*   **Purpose:** Predicts and ranks the student's top matching career paths from their academic history, grades, and interest profiles.
*   **Implementation:** An XGBoost multi-class classifier optimized with Scikit-learn preprocessors and Principal Component Analysis (PCA) to convert high-dimensional academic indicators into compact feature spaces.

### 2. Sentence Embeddings & FAISS Recommendations
*   **Purpose:** Computes the similarity between the student's learning gap and a library of online courses/videos to recommend the best resources.
*   **Architecture:**
    *   **Embeddings:** `all-MiniLM-L6-v2` transformer model maps textual descriptions of courses, videos, and career requirements into a 384-dimensional space.
    *   **Indexing:** FAISS index executes cosine-similarity search, achieving sub-millisecond retrieval speeds for matched learning objects.

---

## 📁 Repository Structure

```text
├── ai/                      # AI models, pre-computed embeddings, and providers
│   ├── embeddings/          # Pre-computed course, job, and student FAISS indexes
│   ├── models/              # Trained XGBoost models and encoder binaries
│   └── providers/           # API integration adapters (Coursera, Udemy, YouTube)
├── backend/                 # API services and business logic
│   ├── api/                 # FastAPI core router, models, and utility handlers
│   ├── rules/               # Roadmap generators, phases, and task libraries
│   └── server/              # ASGI server configuration and endpoints
├── data/                    # Training datasets, inputs, and results
│   └── datasets/            # Student profiles and cleaned jobs datasets
├── docs/                    # Extensive documentation, setup guides, and archives
│   ├── setup/               # Individual setup instructions (Google OAuth, Brevo, DB)
│   └── archive/             # Historical verification checklists
├── frontend/                # Client-facing portal and visualizations
│   ├── dashboard/           # Streamlit administration dashboard
│   ├── mvc/                 # ASP.NET Core MVC Student Portal
│   └── skill-node-network/  # Vite + React interactive network graph
├── reports/                 # PDF report output folders
├── scripts/                 # Administration, setup, and maintenance scripts
├── security/                # Rate-limiting, oauth, and validation modules
├── utils/                   # Shared helpers (parsers, optimizers, vector search)
├── docker-compose.yml       # Production deployment docker configuration
├── Dockerfile               # Backend Docker configuration
├── LICENSE                  # MIT License
└── requirements.txt         # Core Python dependencies
```

---

## ⚙️ Installation & Setup

### Prerequisites
*   **Python:** Version 3.10 or higher
*   **.NET SDK:** Version 6.0 or higher
*   **Node.js & npm:** Version 16.x or higher

### 1. Clone & Configure Environment
Create a copy of `.env.example` as `.env` and configure your API keys, ports, and database credentials:
```bash
cp .env.example .env
```

### 2. Initialize Database
For local development, setup the portable PostgreSQL instance using the provided PowerShell script:
```powershell
powershell -ExecutionPolicy Bypass -File scripts/setup_portable_postgres.ps1
```

### 3. Install Dependencies
Run the install scripts or manually restore packages:
```bash
# Install Python dependencies
pip install -r requirements.txt

# Install Node visualizer dependencies
cd frontend/skill-node-network
npm install
cd ../..
```

---

## 🎮 Usage & Running the Platform

### Automated Launch (Windows)
Double-click or run the full-stack batch launcher:
```bash
.\RUN_FULL_STACK.bat
```
This script will:
1. Start PostgreSQL database services.
2. Initialize database schemas & migrations.
3. Launch the FastAPI AI Brain on `http://127.0.0.1:8000`.
4. Run the Streamlit Dashboard on `http://127.0.0.1:8501`.
5. Run the C# Student Portal on `http://localhost:5000`.

### Manual Launch
If you wish to run the layers independently:
```bash
# 1. Start FastAPI API Gateway
python -m uvicorn backend.api.main:app --host 127.0.0.1 --port 8000

# 2. Start Streamlit Admin Console
streamlit run frontend/dashboard/app.py --server.port 8501

# 3. Start C# Web Application
dotnet run --project frontend/mvc/DigitalTwinMVC/WebApplication1/WebApplication1.csproj --urls=http://localhost:5000
```

---

## 📑 API Reference Summary

| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Verify API health status | No |
| `GET` | `/input_options` | Retrieve canonical profile list inputs | No |
| `POST` | `/create_digital_twin` | Generate or update a student digital twin | Yes (JWT) |
| `POST` | `/api/v1/recommend` | Find course/video vector recommendations | Yes (JWT) |
| `POST` | `/api/v1/pdf` | Build report PDF | Yes (JWT) |

---

## 🖼️ Interface Screenshots

*(Placeholders: Add your interface captures here once running)*

| Student Intake Form | Interactive Node Visualizer | Career Dashboard |
| :---: | :---: | :---: |
| ![Form Page](https://via.placeholder.com/400x250?text=Student+Intake+Form) | ![Node Network](https://via.placeholder.com/400x250?text=Skill+Node+Visualizer) | ![Dashboard](https://via.placeholder.com/400x250?text=Career+Matches+Dashboard) |

---

## 🔮 Future Roadmap Improvements

*   **Multimodal Analytics:** Integrate conversational voice feedback interfaces for career consulting.
*   **Collaborative Student Clustering:** Apply K-means to suggest project partners with complementary skill profiles.
*   **Direct LMS Integrations:** Connect directly to university platforms via LTI standards.

---

## 🤝 Contributors

*   **kh675** (Lead Developer & AI Architect)
*   *Open-source contributions are welcome! Feel free to open a pull request or file issues.*

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
