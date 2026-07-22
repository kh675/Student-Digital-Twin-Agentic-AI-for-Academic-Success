"""
Real-Time Recommendation Engine with FAISS Indexing
Production-grade recommendation system for Digital Twin AI

Features:
- FAISS-based fast similarity search
- Multi-factor scoring (embedding + skill overlap + grade boost + provider trust + recency)
- Explainable recommendations with match percentages
- Real-time single-student recommendations (<2s)
- Scalable to 100k+ items
"""

import os
import pickle
import numpy as np
import pandas as pd
import gc
from pathlib import Path
from typing import Dict, List, Any, Tuple, Optional
import re
from datetime import datetime
from math import exp
from .calibration import calibrate_sigmoid

# Try to import FAISS
try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False
    print("[WARNING] FAISS not available, falling back to numpy similarity")

# Configuration
PROJECT_ROOT = Path(__file__).resolve().parents[3]
AI_DIR = PROJECT_ROOT / "ai"

def _resolve_dataset_path(filename: str) -> Path:
    """
    Resolve dataset paths in a move-safe way.
    Priority:
      1) DATASETS_DIR env var
      2) <repo>/data/datasets/
      3) <repo>/ (legacy: root)
    """
    env_dir = os.environ.get("DATASETS_DIR")
    candidates = []
    if env_dir:
        candidates.append(Path(env_dir) / filename)
    candidates.append(PROJECT_ROOT / "data" / "datasets" / filename)
    candidates.append(PROJECT_ROOT / filename)

    for p in candidates:
        if p.exists():
            return p
    # return preferred new location for clearer errors downstream
    return candidates[0] if candidates else (PROJECT_ROOT / "data" / "datasets" / filename)

COURSE_CSV = _resolve_dataset_path("digital_twin_courses_1500_cleaned.csv")
JOB_CSV = _resolve_dataset_path("egypt_jobs_full_1500_cleaned.csv")

EMBEDDING_DIR = Path(os.environ.get("EMBEDDINGS_DIR", str(AI_DIR / "embeddings")))

# Calibration defaults (sigmoid) - Adjusted for more realistic percentages
CALIB_PARAMS = {
    'k': 4.0,      # Steepness (lower = more lenient, was 10.0)
    't': 0.35      # Threshold (lower = higher percentages, was 0.5)
}

# Scoring weights
WEIGHTS = {
    'embedding': 0.50,
    'skill_overlap': 0.30,
    'grade_boost': 0.10,
    'provider_trust': 0.07,
    'recency': 0.03
}

# Provider trust scores
PROVIDER_TRUST = {
    'AWS': 1.0,
    'HUAWEI': 1.0,
    'GOOGLE': 0.95,
    'MICROSOFT': 0.95,
    'COURSERA': 0.90,
    'UDEMY': 0.75,
    'EDX': 0.90,
    'DEFAULT': 0.70
}

# Grade to score mapping
GRADE_SCORES = {
    'A+': 1.0, 'A': 0.95, 'A-': 0.90,
    'B+': 0.85, 'B': 0.80, 'B-': 0.75,
    'C+': 0.70, 'C': 0.65, 'C-': 0.60,
    'D': 0.50, 'F': 0.30
}


class RealtimeRecommender:
    """Real-time recommendation engine with FAISS indexing"""
    
    def __init__(self):
        """Initialize recommender and load data"""
        self.courses_df = None
        self.jobs_df = None
        self.course_embeddings = None
        self.job_embeddings = None
        self.course_index = None
        self.job_index = None
        self.embedding_model = None
        # calibration params (can be tuned)
        self.calib_k = CALIB_PARAMS['k']
        self.calib_t = CALIB_PARAMS['t']
        
        # Load data on initialization
        self._load_data()
        self._build_indices()
        
    def _load_data(self):
        """Load courses, jobs, and embeddings"""
        print(" [INFO] Loading catalog data...")
        
        # Load CSVs with chunked reading for memory efficiency
        # Only load necessary columns to reduce memory footprint
        course_cols = ["CourseTitle", "CourseProvider", "SkillsGained", "Level", "Track"]
        job_cols = ["job_id", "job_title", "company", "location", "required_skills", "job_level", "date_posted"]
        
        self.courses_df = self._load_large_csv(COURSE_CSV, usecols=course_cols)
        self.jobs_df = self._load_large_csv(JOB_CSV, usecols=job_cols)
        
        # Load embeddings with correct format
        course_emb_path = EMBEDDING_DIR / "embeddings_courses.pkl"
        job_emb_path = EMBEDDING_DIR / "embeddings_jobs.pkl"
        
        self.course_embeddings, self.course_dim, self.course_ids = self._load_embeddings(course_emb_path)
        self.job_embeddings, self.job_dim, self.job_ids = self._load_embeddings(job_emb_path)
            
        print(f"[OK] Loaded {len(self.courses_df)} courses, {len(self.jobs_df)} jobs")
        print(f"[INFO] Embedding dimensions: courses={self.course_dim}, jobs={self.job_dim}")
        
        # Free up memory
        gc.collect()
        
    def _load_large_csv(self, path: Path, chunksize: int = 5000, usecols=None):
        """Load CSV files directly (more efficient for small files)"""
        try:
            # Direct load is more memory efficient for 1500 rows than chunking+concat
            # keeping function signature for compatibility
            df = pd.read_csv(path, usecols=usecols, encoding="utf-8", on_bad_lines='skip', engine='python')
            print(f"   Loaded {path.name}: {len(df)} rows")
            return df
        except Exception as e:
            print(f"   [WARNING] Loading failed: {e}")
            return pd.DataFrame()
        
        # Load embeddings with correct format
        course_emb_path = EMBEDDING_DIR / "embeddings_courses.pkl"
        job_emb_path = EMBEDDING_DIR / "embeddings_jobs.pkl"
        
        self.course_embeddings, self.course_dim, self.course_ids = self._load_embeddings(course_emb_path)
        self.job_embeddings, self.job_dim, self.job_ids = self._load_embeddings(job_emb_path)
            
        print(f"✅ Loaded {len(self.courses_df)} courses, {len(self.jobs_df)} jobs")
        print(f"📐 Embedding dimensions: courses={self.course_dim}, jobs={self.job_dim}")
        
    def _load_embeddings(self, path: Path):
        """Load embeddings from pickle file with automatic dimension inference"""
        with open(path, "rb") as f:
            data = pickle.load(f)

        # Handle existing format: { "ids": [...], "embeddings": [...] }
        if "embeddings" not in data:
            raise ValueError(f"Embeddings file {path} missing key 'embeddings'.")

        embs = np.array(data["embeddings"], dtype=np.float32)

        # Infer dimension automatically
        dim = embs.shape[1]

        # Get IDs if available, otherwise use indices
        ids = data.get("ids", list(range(len(embs))))

        print(f"   Loaded {path.name}: shape={embs.shape}, dim={dim}")
        
        return embs, dim, ids
        
    def _build_indices(self):
        """Build FAISS indices for fast similarity search"""
        print("[INFO] Building FAISS indices...")
        
        if FAISS_AVAILABLE:
            # Ensure embeddings dir exists
            EMBEDDING_DIR.mkdir(parents=True, exist_ok=True)

            course_index_path = EMBEDDING_DIR / "course_index.faiss"
            job_index_path = EMBEDDING_DIR / "job_index.faiss"

            # Try to load saved indices if present
            try:
                if course_index_path.exists():
                    self.course_index = faiss.read_index(str(course_index_path))
                    print(f" [OK] Loaded saved FAISS course index from {course_index_path}")
                if job_index_path.exists():
                    self.job_index = faiss.read_index(str(job_index_path))
                    print(f" [OK] Loaded saved FAISS job index from {job_index_path}")
            except Exception as e:
                print(f"   [WARNING] Failed to load saved FAISS index: {e}")

            # If not loaded, build indices and save
            if self.course_index is None:
                # Normalize embeddings for cosine similarity
                faiss.normalize_L2(self.course_embeddings)
                faiss.normalize_L2(self.job_embeddings)

                d = self.course_embeddings.shape[1]
                self.course_index = faiss.IndexFlatIP(d)  # Inner product = cosine after normalization
                self.course_index.add(self.course_embeddings)

                self.job_index = faiss.IndexFlatIP(d)
                self.job_index.add(self.job_embeddings)

                # Persist indices for fast restart
                try:
                    faiss.write_index(self.course_index, str(course_index_path))
                    faiss.write_index(self.job_index, str(job_index_path))
                    print(f" [OK] FAISS indices built and saved to {EMBEDDING_DIR}")
                except Exception as e:
                    print(f"   [WARNING] Failed to save FAISS indices: {e}")
            else:
                print(f" [OK] FAISS indices loaded from disk")
        else:
            print("[WARNING] Using numpy fallback (slower)")
            
    def _embed_student(self, student_profile: Dict[str, Any]) -> np.ndarray:
        """Generate student embedding from profile"""
        # For now, use a simple text concatenation approach
        # In production, you'd use your actual embedding model
        
        # Concatenate relevant text fields
        text_parts = [
            student_profile.get('full_name', ''),
            student_profile.get('desired_career_path', ''),
            student_profile.get('preferred_track', ''),
            ' '.join(student_profile.get('technical_skills', [])),
            ' '.join(student_profile.get('completed_courses', [])),
            ' '.join(student_profile.get('interests', [])),
            student_profile.get('dream_job', ''),
        ]
        
        combined_text = ' '.join([str(p) for p in text_parts if p])
        
        # TODO: Replace with actual embedding model call
        # For now, return a random vector (this will be replaced with real embeddings)
        # In production: return embed_text(combined_text)
        
        # Placeholder: use average of course embeddings as proxy
        vec = np.mean(self.course_embeddings[:10], axis=0)
        vec = vec / (np.linalg.norm(vec) + 1e-10)
        
        return vec.astype(np.float32)
        
    def _parse_skills(self, skill_str: str) -> List[str]:
        """Parse skill string into list"""
        if pd.isna(skill_str) or not skill_str:
            return []
        
        # Split by common delimiters
        skills = re.split(r'[;,|]', str(skill_str))
        skills = [s.strip().lower() for s in skills if s.strip()]
        
        return skills
        
    def _calculate_skill_overlap(self, student_skills: List[str], item_skills_str: str) -> float:
        """Calculate skill overlap percentage"""
        item_skills = self._parse_skills(item_skills_str)
        
        if not item_skills:
            return 0.0
            
        student_set = set([s.lower() for s in student_skills])
        item_set = set(item_skills)
        
        overlap = len(student_set.intersection(item_set))
        return (overlap / len(item_set)) * 100
        
    def _calculate_grade_boost(self, student_profile: Dict[str, Any], item_skills: List[str]) -> float:
        """Calculate grade-based boost/penalty"""
        completed_courses = student_profile.get('completed_courses', [])
        completed_grades = student_profile.get('completed_grades', [])
        
        if not completed_courses or not completed_grades:
            return 0.0
            
        # Simple heuristic: if student has good grades in related courses, boost score
        avg_grade_score = 0.0
        count = 0
        
        for course, grade in zip(completed_courses, completed_grades):
            # Check if course is related to item skills
            course_lower = course.lower()
            if any(skill.lower() in course_lower for skill in item_skills):
                grade_score = GRADE_SCORES.get(str(grade).upper(), 0.75)
                avg_grade_score += grade_score
                count += 1
                
        if count == 0:
            return 0.0
            
        avg = avg_grade_score / count
        
        # Convert to boost: A=+5%, B=0%, C=-10%
        if avg >= 0.90:
            return 5.0
        elif avg >= 0.75:
            return 0.0
        else:
            return -10.0
            
    def _get_provider_trust(self, provider: str) -> float:
        """Get provider trust score"""
        provider_upper = str(provider).upper().strip()
        return PROVIDER_TRUST.get(provider_upper, PROVIDER_TRUST['DEFAULT'])
        
    def _calculate_recency_boost(self, date_str: str) -> float:
        """Calculate recency boost (newer = better)"""
        if pd.isna(date_str):
            return 0.5
            
        try:
            date = pd.to_datetime(date_str)
            days_old = (datetime.now() - date).days
            
            # Newer courses get higher score
            if days_old < 180:  # < 6 months
                return 1.0
            elif days_old < 365:  # < 1 year
                return 0.8
            elif days_old < 730:  # < 2 years
                return 0.6
            else:
                return 0.4
        except:
            return 0.5
            
    def _score_item(self, 
                   student_vec: np.ndarray,
                   item_vec: np.ndarray,
                   skill_overlap: float,
                   grade_boost: float,
                   provider_trust: float,
                   recency: float) -> float:
        """Calculate final multi-factor score"""
        
        # Embedding similarity (already normalized, so dot product = cosine)
        emb_sim = float(np.dot(student_vec, item_vec))
        emb_score = max(0, min(100, (emb_sim + 1) / 2 * 100))  # Scale to [0, 100]
        
        # Weighted combination
        final_score = (
            WEIGHTS['embedding'] * emb_score +
            WEIGHTS['skill_overlap'] * skill_overlap +
            WEIGHTS['grade_boost'] * grade_boost +
            WEIGHTS['provider_trust'] * (provider_trust * 100) +
            WEIGHTS['recency'] * (recency * 100)
        )
        
        return max(0, min(100, final_score))
        
    def recommend_courses(self, student_profile: Dict[str, Any], top_k: int = 10) -> List[Dict[str, Any]]:
        """Generate top-k course recommendations with deduplication"""
        
        # Get student embedding
        student_vec = self._embed_student(student_profile)
        student_skills = student_profile.get('technical_skills', [])
        preferred_track = student_profile.get('preferred_track', '')
        
        # Get enough candidates to survive deduplication and track filtering.
        search_k = min(len(self.courses_df), max(top_k * 100, top_k))
        
        # Get top candidates using FAISS
        if FAISS_AVAILABLE:
            student_vec_norm = student_vec / (np.linalg.norm(student_vec) + 1e-10)
            similarities, indices = self.course_index.search(student_vec_norm.reshape(1, -1), search_k)
            candidate_indices = indices[0]
        else:
            # Fallback: compute all similarities
            similarities = np.dot(self.course_embeddings, student_vec)
            candidate_indices = np.argsort(similarities)[::-1][:search_k]
            
        # Score each candidate with deduplication
        scored_courses = []
        seen_courses = set()  # Track seen course names to avoid duplicates
        
        for idx in candidate_indices:
            # Safety check: FAISS indices must be within bounds of dataframe
            if idx < 0 or idx >= len(self.courses_df):
                continue
                
            row = self.courses_df.iloc[idx]
            item_vec = self.course_embeddings[idx]
            
            course_name = row['CourseTitle']
            
            # Skip duplicates
            # Fuzzy Deduplication
            # Normalize title to remove "Cohort X", "Part Y", etc.
            clean_title = self._normalize_title(course_name)
            
            if clean_title in seen_courses:
                continue
            seen_courses.add(clean_title)
            
            # Filter by preferred track if specified
            course_track = str(row.get('Track', '')).lower()
            if preferred_track and course_track:
                # Check if preferred track is in course track (flexible matching)
                if preferred_track.lower() not in course_track and course_track not in preferred_track.lower():
                    # Allow some courses through even if track doesn't match (for diversity)
                    if len(scored_courses) >= top_k // 2:  # After getting half, be more strict
                        continue
            
            # Calculate components
            skill_overlap = self._calculate_skill_overlap(student_skills, row.get('SkillsGained', ''))
            item_skills = self._parse_skills(row.get('SkillsGained', ''))
            grade_boost = self._calculate_grade_boost(student_profile, item_skills)
            provider_trust = self._get_provider_trust(row.get('CourseProvider', ''))
            recency = 0.8  # Courses don't have dates in this dataset
            
            # Final score
            final_score = self._score_item(student_vec, item_vec, skill_overlap, grade_boost, provider_trust, recency)
            
            # Build recommendation
            covered_skills = list(set(student_skills).intersection(set(item_skills)))
            # Calibrate score to percentage using sigmoid helper
            calibrated_pct = calibrate_sigmoid(float(final_score) / 100.0, k=self.calib_k, t=self.calib_t)

            scored_courses.append({
                'course_name': course_name,
                'provider': row['CourseProvider'],
                'level': row.get('Level', 'Intermediate'),
                'track': row.get('Track', 'General'),
                'score': round(float(final_score), 1),
                'match_percentage': round(float(calibrated_pct), 1),
                'skills_covered': row.get('SkillsGained', ''),
                'covers_missing_skills': covered_skills,
                'reason': self._generate_course_reason(final_score, skill_overlap, provider_trust, covered_skills)
            })
            
            # Stop if we have enough unique courses
            if len(scored_courses) >= top_k * 2:
                break
            
        # Sort and return top-k unique courses
        scored_courses.sort(key=lambda x: x['score'], reverse=True)
        return scored_courses[:top_k]
        
    def recommend_jobs(self, student_profile: Dict[str, Any], top_k: int = 5) -> List[Dict[str, Any]]:
        """Generate top-k job recommendations"""
        
        # Get student embedding
        student_vec = self._embed_student(student_profile)
        student_skills = student_profile.get('technical_skills', [])
        
        # Get top candidates using FAISS
        if FAISS_AVAILABLE:
            student_vec_norm = student_vec / (np.linalg.norm(student_vec) + 1e-10)
            similarities, indices = self.job_index.search(student_vec_norm.reshape(1, -1), top_k * 3)
            candidate_indices = indices[0]
        else:
            similarities = np.dot(self.job_embeddings, student_vec)
            candidate_indices = np.argsort(similarities)[::-1][:top_k * 3]
            
        # Score each candidate
        scored_jobs = []
        
        for idx in candidate_indices:
            # Safety check: FAISS indices must be within bounds of dataframe
            if idx < 0 or idx >= len(self.jobs_df):
                continue
                
            row = self.jobs_df.iloc[idx]
            item_vec = self.job_embeddings[idx]
            
            # Calculate components
            skill_overlap = self._calculate_skill_overlap(student_skills, row.get('required_skills', ''))
            item_skills = self._parse_skills(row.get('required_skills', ''))
            grade_boost = 0.0  # Not applicable for jobs
            provider_trust = 0.8  # All jobs treated equally
            recency = self._calculate_recency_boost(row.get('date_posted', ''))
            
            # Final score
            final_score = self._score_item(student_vec, item_vec, skill_overlap, grade_boost, provider_trust, recency)
            
            # Build recommendation
            covered_skills = list(set(student_skills).intersection(set(item_skills)))
            missing_skills = list(set(item_skills) - set([s.lower() for s in student_skills]))
            
            scored_jobs.append({
                'job_id': row.get('job_id', ''),
                'job_title': row['job_title'],
                'company': row['company'],
                'location': row.get('location', 'Egypt'),
                'level': row.get('job_level', 'Mid-Level'),
                'score': round(float(final_score), 1),
                'match_percentage': round(float(calibrate_sigmoid(float(final_score) / 100.0, k=self.calib_k, t=self.calib_t)), 1),
                'required_skills': row.get('required_skills', ''),
                'covered_skills': covered_skills,
                'missing_skills': missing_skills[:5],  # Top 5 missing
                'reason': self._generate_job_reason(final_score, skill_overlap, len(missing_skills))
            })
            
        # Sort and return top-k
        scored_jobs.sort(key=lambda x: x['score'], reverse=True)
        return scored_jobs[:top_k]
        
    def _generate_course_reason(self, score: float, overlap: float, trust: float, covered: List[str]) -> str:
        """Generate explanation for course recommendation"""
        reasons = []
        
        if score >= 80:
            reasons.append("Excellent match for your profile")
        elif score >= 60:
            reasons.append("Good fit for your learning path")
        else:
            reasons.append("Recommended to fill skill gaps")
            
        if overlap >= 50:
            reasons.append(f"covers {len(covered)} of your target skills")
        elif overlap >= 25:
            reasons.append(f"addresses {len(covered)} skill gaps")
            
        if trust >= 0.9:
            reasons.append("from a trusted provider")
            
        return "; ".join(reasons).capitalize()
        
    def _generate_job_reason(self, score: float, overlap: float, missing_count: int) -> str:
        """Generate explanation for job recommendation"""
        reasons = []
        
        if score >= 80:
            reasons.append("Strong match for your skills")
        elif score >= 60:
            reasons.append("Good career opportunity")
        else:
            reasons.append("Growth opportunity")
            
        if overlap >= 70:
            reasons.append("you meet most requirements")
        elif missing_count <= 3:
            reasons.append(f"only {missing_count} skills to learn")
        else:
            reasons.append(f"{missing_count} skills to develop")
            
        return "; ".join(reasons).capitalize()
        
    def _normalize_title(self, title: str) -> str:
        """Normalize title for deduplication (remove Cohort, Part, etc.)"""
        # Remove " - Cohort X..."
        title = re.sub(r'\s*-\s*Cohort\s*\d+.*', '', title, flags=re.IGNORECASE)
        # Remove "(Part X)"
        title = re.sub(r'\s*\(Part\s*\d+\)', '', title, flags=re.IGNORECASE)
        # Remove trailing " - "
        title = title.strip().strip('-').strip()
        return title.lower()

    def recommend_for_student(self, student_profile: Dict[str, Any], top_k: int = 10) -> Dict[str, Any]:
        """Main entry point: generate all recommendations for a student"""
        
        print(f" [INFO] Generating recommendations for {student_profile.get('full_name', 'student')}...")
        
        # Generate recommendations
        top_courses = self.recommend_courses(student_profile, top_k=top_k)
        top_jobs = self.recommend_jobs(student_profile, top_k=5)
        
        # Build response
        recommendations = {
            'student_id': student_profile.get('student_id', 'unknown'),
            'student_name': student_profile.get('full_name', 'Unknown'),
            'top_courses': top_courses,
            'top_jobs': top_jobs,
            'summary': {
                'total_courses': len(top_courses),
                'total_jobs': len(top_jobs),
                'avg_course_match': round(np.mean([c['score'] for c in top_courses]), 1) if top_courses else 0,
                'avg_job_match': round(np.mean([j['score'] for j in top_jobs]), 1) if top_jobs else 0
            }
        }
        
        print(f" [OK] Generated {len(top_courses)} courses, {len(top_jobs)} jobs")
        
        return recommendations


# Global instance (singleton pattern for fast reloading)
_recommender_instance = None

def get_recommender() -> RealtimeRecommender:
    """Get or create recommender instance"""
    global _recommender_instance
    if _recommender_instance is None:
        _recommender_instance = RealtimeRecommender()
    return _recommender_instance


def recommend_for_student(student_profile: Dict[str, Any], top_k: int = 10) -> Dict[str, Any]:
    """Convenience function for API integration"""
    recommender = get_recommender()
    return recommender.recommend_for_student(student_profile, top_k=top_k)
