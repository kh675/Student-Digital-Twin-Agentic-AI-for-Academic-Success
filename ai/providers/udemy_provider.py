"""
Udemy RapidAPI Provider
"""
import os
import requests
from typing import List, Dict, Any, Optional


class UdemyProvider:
    """Udemy API wrapper via RapidAPI"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("UDEMY_RAPIDAPI_KEY")
        self.base_url = "https://udemy.p.rapidapi.com/api-2.0/courses"
    
    def search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search Udemy courses"""
        if not self.api_key:
            return self._mock_search(query, limit)
        
        try:
            params = {"search": query, "page_size": limit}
            headers = {
                "X-RapidAPI-Key": self.api_key,
                "X-RapidAPI-Host": "udemy.p.rapidapi.com"
            }
            
            response = requests.get(self.base_url, params=params, headers=headers, timeout=10)
            
            if response.status_code == 200:
                return self._parse_response(response.json())
            else:
                return self._mock_search(query, limit)
        
        except Exception as e:
            print(f"⚠️  Udemy API error: {e}")
            return self._mock_search(query, limit)
    
    def _parse_response(self, data: dict) -> List[Dict[str, Any]]:
        """Parse Udemy API response"""
        courses = []
        for item in data.get("results", [])[:10]:
            instructors = item.get("visible_instructors", [])
            instructor = instructors[0].get("display_name", "N/A") if instructors else "N/A"
            
            courses.append({
                "title": item.get("title", "N/A"),
                "provider": "Udemy",
                "instructor": instructor,
                "rating": round(item.get("avg_rating", 0), 1),
                "students": item.get("num_subscribers", 0),
                "duration": item.get("content_info", "N/A"),
                "level": item.get("instructional_level", "Beginner"),
                "price": f"${item.get('price', '0')}",
                "url": f"https://udemy.com{item.get('url', '')}",
                "skills": []
            })
        return courses
    
    def _mock_search(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """Mock search results"""
        return [{
            "title": f"Complete {query} Bootcamp",
            "provider": "Udemy",
            "instructor": "Industry Expert",
            "rating": 4.7,
            "students": 100000,
            "duration": "20 hours",
            "level": "Beginner",
            "price": "$19.99",
            "url": f"https://udemy.com/course/{query.lower().replace(' ', '-')}",
            "skills": [query]
        } for _ in range(min(limit, 3))]

