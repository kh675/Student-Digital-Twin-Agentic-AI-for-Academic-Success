"""
Course Provider API Integrations
Structure for integrating with real APIs:
- Coursera Catalog API
- Udemy RapidAPI
- edX OpenAPI
- Kaggle Courses
- YouTube Playlists

Note: Currently uses mock data when API keys are not available.
In production, add API keys to environment variables.
"""
import os
import requests
from typing import Dict, List, Any, Optional
from pathlib import Path
import time


class CourseProviderAPIs:
    """Course provider API integrations"""
    
    def __init__(self):
        """Initialize API clients"""
        self.api_keys = self._load_api_keys()
        self.base_dir = Path(__file__).resolve().parents[1]
    
    def _load_api_keys(self) -> Dict[str, Optional[str]]:
        """Load API keys from environment variables"""
        return {
            "coursera": os.getenv("COURSERA_API_KEY"),
            "udemy": os.getenv("UDEMY_RAPIDAPI_KEY"),
            "edx": os.getenv("EDX_API_KEY"),
            "kaggle": os.getenv("KAGGLE_API_KEY"),
            "youtube": os.getenv("YOUTUBE_API_KEY")
        }
    
    def search_coursera(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search Coursera courses
        
        Args:
            query: Search query
            limit: Maximum results
            
        Returns:
            List of course dictionaries
        """
        api_key = self.api_keys.get("coursera")
        
        if not api_key:
            return self._mock_coursera_results(query, limit)
        
        try:
            # Coursera Catalog API endpoint
            url = "https://api.coursera.org/api/courses.v1"
            params = {
                "q": "search",
                "query": query,
                "fields": "name,description,primaryLanguages,partnerIds",
                "limit": limit
            }
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return self._parse_coursera_response(data)
            else:
                print(f"⚠️  Coursera API error: {response.status_code}")
                return self._mock_coursera_results(query, limit)
        
        except Exception as e:
            print(f"⚠️  Coursera API exception: {e}")
            return self._mock_coursera_results(query, limit)
    
    def search_udemy(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search Udemy courses via RapidAPI
        
        Args:
            query: Search query
            limit: Maximum results
            
        Returns:
            List of course dictionaries
        """
        api_key = self.api_keys.get("udemy")
        
        if not api_key:
            return self._mock_udemy_results(query, limit)
        
        try:
            # Udemy RapidAPI endpoint
            url = "https://udemy.p.rapidapi.com/api-2.0/courses"
            params = {
                "search": query,
                "page_size": limit
            }
            headers = {
                "X-RapidAPI-Key": api_key,
                "X-RapidAPI-Host": "udemy.p.rapidapi.com"
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return self._parse_udemy_response(data)
            else:
                print(f"⚠️  Udemy API error: {response.status_code}")
                return self._mock_udemy_results(query, limit)
        
        except Exception as e:
            print(f"⚠️  Udemy API exception: {e}")
            return self._mock_udemy_results(query, limit)
    
    def search_edx(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search edX courses
        
        Args:
            query: Search query
            limit: Maximum results
            
        Returns:
            List of course dictionaries
        """
        api_key = self.api_keys.get("edx")
        
        if not api_key:
            return self._mock_edx_results(query, limit)
        
        try:
            # edX OpenAPI endpoint
            url = "https://courses.edx.org/api/courses/v1/courses"
            params = {
                "search_term": query,
                "page_size": limit
            }
            headers = {
                "Authorization": f"JWT {api_key}",
                "Content-Type": "application/json"
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return self._parse_edx_response(data)
            else:
                print(f"⚠️  edX API error: {response.status_code}")
                return self._mock_edx_results(query, limit)
        
        except Exception as e:
            print(f"⚠️  edX API exception: {e}")
            return self._mock_edx_results(query, limit)
    
    def search_kaggle(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search Kaggle Learn courses
        
        Args:
            query: Search query
            limit: Maximum results
            
        Returns:
            List of course dictionaries
        """
        # Kaggle courses are free and don't require API key for public data
        try:
            # Kaggle Learn API (public)
            url = "https://www.kaggle.com/api/v1/courses"
            params = {
                "search": query,
                "limit": limit
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return self._parse_kaggle_response(data)
            else:
                return self._mock_kaggle_results(query, limit)
        
        except Exception as e:
            print(f"⚠️  Kaggle API exception: {e}")
            return self._mock_kaggle_results(query, limit)
    
    def search_youtube_playlists(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search YouTube learning playlists
        
        Args:
            query: Search query
            limit: Maximum results
            
        Returns:
            List of playlist dictionaries
        """
        api_key = self.api_keys.get("youtube")
        
        if not api_key:
            return self._mock_youtube_results(query, limit)
        
        try:
            # YouTube Data API v3
            url = "https://www.googleapis.com/youtube/v3/search"
            params = {
                "part": "snippet",
                "q": f"{query} course tutorial",
                "type": "playlist",
                "maxResults": limit,
                "key": api_key
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return self._parse_youtube_response(data)
            else:
                print(f"⚠️  YouTube API error: {response.status_code}")
                return self._mock_youtube_results(query, limit)
        
        except Exception as e:
            print(f"⚠️  YouTube API exception: {e}")
            return self._mock_youtube_results(query, limit)
    
    # Mock data generators (used when APIs unavailable)
    
    def _mock_coursera_results(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """Generate mock Coursera results"""
        return [
            {
                "title": f"{query} Specialization",
                "provider": "Coursera",
                "instructor": "Top University",
                "rating": 4.5,
                "students": 50000,
                "duration": "4 months",
                "level": "Intermediate",
                "price": "Free (audit) / $49/month",
                "url": f"https://coursera.org/learn/{query.lower().replace(' ', '-')}"
            }
            for _ in range(min(limit, 3))
        ]
    
    def _mock_udemy_results(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """Generate mock Udemy results"""
        return [
            {
                "title": f"Complete {query} Bootcamp",
                "provider": "Udemy",
                "instructor": "Industry Expert",
                "rating": 4.7,
                "students": 100000,
                "duration": "20 hours",
                "level": "Beginner",
                "price": "$19.99",
                "url": f"https://udemy.com/course/{query.lower().replace(' ', '-')}"
            }
            for _ in range(min(limit, 3))
        ]
    
    def _mock_edx_results(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """Generate mock edX results"""
        return [
            {
                "title": f"{query} Professional Certificate",
                "provider": "edX",
                "instructor": "MIT/Harvard",
                "rating": 4.6,
                "students": 30000,
                "duration": "6 months",
                "level": "Advanced",
                "price": "Free (audit) / $300",
                "url": f"https://edx.org/course/{query.lower().replace(' ', '-')}"
            }
            for _ in range(min(limit, 2))
        ]
    
    def _mock_kaggle_results(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """Generate mock Kaggle results"""
        return [
            {
                "title": f"{query} Micro-Course",
                "provider": "Kaggle",
                "instructor": "Kaggle Team",
                "rating": 4.9,
                "students": 200000,
                "duration": "4 hours",
                "level": "Beginner",
                "price": "Free",
                "url": f"https://kaggle.com/learn/{query.lower().replace(' ', '-')}"
            }
            for _ in range(min(limit, 2))
        ]
    
    def _mock_youtube_results(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """Generate mock YouTube results"""
        return [
            {
                "title": f"{query} Full Course",
                "provider": "YouTube",
                "instructor": "Tech Channel",
                "rating": 4.4,
                "students": 0,
                "duration": "10 hours",
                "level": "Beginner",
                "price": "Free",
                "url": f"https://youtube.com/playlist/{query.lower().replace(' ', '-')}"
            }
            for _ in range(min(limit, 2))
        ]
    
    # Response parsers (for real API responses)
    
    def _parse_coursera_response(self, data: dict) -> List[Dict[str, Any]]:
        """Parse Coursera API response"""
        courses = []
        for item in data.get("elements", [])[:10]:
            courses.append({
                "title": item.get("name", "N/A"),
                "provider": "Coursera",
                "instructor": ", ".join(item.get("partnerIds", [])),
                "rating": 4.5,  # Default
                "students": 0,
                "duration": "N/A",
                "level": "Intermediate",
                "price": "Free (audit) / $49/month",
                "url": f"https://coursera.org/learn/{item.get('slug', '')}"
            })
        return courses
    
    def _parse_udemy_response(self, data: dict) -> List[Dict[str, Any]]:
        """Parse Udemy API response"""
        courses = []
        for item in data.get("results", [])[:10]:
            courses.append({
                "title": item.get("title", "N/A"),
                "provider": "Udemy",
                "instructor": item.get("visible_instructors", [{}])[0].get("display_name", "N/A"),
                "rating": item.get("avg_rating", 0),
                "students": item.get("num_subscribers", 0),
                "duration": f"{item.get('content_info', 'N/A')}",
                "level": item.get("instructional_level", "Beginner"),
                "price": f"${item.get('price', '0')}",
                "url": f"https://udemy.com{item.get('url', '')}"
            })
        return courses
    
    def _parse_edx_response(self, data: dict) -> List[Dict[str, Any]]:
        """Parse edX API response"""
        courses = []
        for item in data.get("results", [])[:10]:
            courses.append({
                "title": item.get("name", "N/A"),
                "provider": "edX",
                "instructor": item.get("org", "N/A"),
                "rating": 4.6,
                "students": 0,
                "duration": "N/A",
                "level": "Intermediate",
                "price": "Free (audit)",
                "url": f"https://edx.org/course/{item.get('course_id', '')}"
            })
        return courses
    
    def _parse_kaggle_response(self, data: dict) -> List[Dict[str, Any]]:
        """Parse Kaggle API response"""
        courses = []
        for item in data.get("courses", [])[:10]:
            courses.append({
                "title": item.get("title", "N/A"),
                "provider": "Kaggle",
                "instructor": "Kaggle Team",
                "rating": 4.9,
                "students": item.get("enrollments", 0),
                "duration": f"{item.get('lessons', 0)} lessons",
                "level": "Beginner",
                "price": "Free",
                "url": f"https://kaggle.com/learn/{item.get('slug', '')}"
            })
        return courses
    
    def _parse_youtube_response(self, data: dict) -> List[Dict[str, Any]]:
        """Parse YouTube API response"""
        courses = []
        for item in data.get("items", [])[:10]:
            snippet = item.get("snippet", {})
            courses.append({
                "title": snippet.get("title", "N/A"),
                "provider": "YouTube",
                "instructor": snippet.get("channelTitle", "N/A"),
                "rating": 4.4,
                "students": 0,
                "duration": "N/A",
                "level": "Beginner",
                "price": "Free",
                "url": f"https://youtube.com/playlist?list={item.get('id', {}).get('playlistId', '')}"
            })
        return courses

