"""
edX OpenAPI Provider
"""
import os
import requests
from typing import List, Dict, Any, Optional


class EdXProvider:
    """edX API wrapper"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("EDX_API_KEY")
        self.base_url = "https://courses.edx.org/api/courses/v1/courses"
    
    def search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search edX courses"""
        if not self.api_key:
            return self._mock_search(query, limit)
        
        try:
            params = {"search_term": query, "page_size": limit}
            headers = {
                "Authorization": f"JWT {self.api_key}",
                "Content-Type": "application/json"
            }
            
            response = requests.get(self.base_url, params=params, headers=headers, timeout=10)
            
            if response.status_code == 200:
                return self._parse_response(response.json())
            else:
                return self._mock_search(query, limit)
        
        except Exception as e:
            print(f"⚠️  edX API error: {e}")
            return self._mock_search(query, limit)
    
    def _parse_response(self, data: dict) -> List[Dict[str, Any]]:
        """Parse edX API response"""
        courses = []
        for item in data.get("results", [])[:10]:
            courses.append({
                "title": item.get("name", "N/A"),
                "provider": "edX",
                "instructor": item.get("org", "N/A"),
                "rating": 4.6,
                "students": 0,
                "duration": "6 months",
                "level": "Intermediate",
                "price": "Free (audit) / $300",
                "url": f"https://edx.org/course/{item.get('course_id', '')}",
                "skills": []
            })
        return courses
    
    def _mock_search(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """Mock search results"""
        return [{
            "title": f"{query} Professional Certificate",
            "provider": "edX",
            "instructor": "MIT/Harvard",
            "rating": 4.6,
            "students": 30000,
            "duration": "6 months",
            "level": "Advanced",
            "price": "Free (audit) / $300",
            "url": f"https://edx.org/course/{query.lower().replace(' ', '-')}",
            "skills": [query]
        } for _ in range(min(limit, 2))]

