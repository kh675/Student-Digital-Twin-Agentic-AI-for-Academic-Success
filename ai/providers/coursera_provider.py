"""
Coursera Catalog API Provider
"""
import os
import requests
from typing import List, Dict, Any, Optional


class CourseraProvider:
    """Coursera API wrapper"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("COURSERA_API_KEY")
        self.base_url = "https://api.coursera.org/api/courses.v1"
    
    def search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search Coursera courses"""
        if not self.api_key:
            return self._mock_search(query, limit)
        
        try:
            params = {
                "q": "search",
                "query": query,
                "fields": "name,description,primaryLanguages,partnerIds,slug",
                "limit": limit
            }
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            response = requests.get(self.base_url, params=params, headers=headers, timeout=10)
            
            if response.status_code == 200:
                return self._parse_response(response.json())
            else:
                return self._mock_search(query, limit)
        
        except Exception as e:
            print(f"⚠️  Coursera API error: {e}")
            return self._mock_search(query, limit)
    
    def _parse_response(self, data: dict) -> List[Dict[str, Any]]:
        """Parse Coursera API response"""
        courses = []
        for item in data.get("elements", [])[:10]:
            courses.append({
                "title": item.get("name", "N/A"),
                "provider": "Coursera",
                "instructor": ", ".join(item.get("partnerIds", [])) or "Coursera",
                "rating": 4.5,
                "students": 0,
                "duration": "4 months",
                "level": "Intermediate",
                "price": "Free (audit) / $49/month",
                "url": f"https://coursera.org/learn/{item.get('slug', '')}",
                "skills": []
            })
        return courses
    
    def _mock_search(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """Mock search results"""
        return [{
            "title": f"{query} Specialization",
            "provider": "Coursera",
            "instructor": "Top University",
            "rating": 4.5,
            "students": 50000,
            "duration": "4 months",
            "level": "Intermediate",
            "price": "Free (audit) / $49/month",
            "url": f"https://coursera.org/learn/{query.lower().replace(' ', '-')}",
            "skills": [query]
        } for _ in range(min(limit, 3))]

