"""
YouTube Data API Provider
"""
import os
import requests
from typing import List, Dict, Any, Optional


class YouTubeProvider:
    """YouTube Data API wrapper"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("YOUTUBE_API_KEY")
        self.base_url = "https://www.googleapis.com/youtube/v3/search"
    
    def search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search YouTube learning playlists"""
        if not self.api_key:
            return self._mock_search(query, limit)
        
        try:
            params = {
                "part": "snippet",
                "q": f"{query} course tutorial",
                "type": "playlist",
                "maxResults": limit,
                "key": self.api_key
            }
            
            response = requests.get(self.base_url, params=params, timeout=10)
            
            if response.status_code == 200:
                return self._parse_response(response.json())
            else:
                return self._mock_search(query, limit)
        
        except Exception as e:
            print(f"⚠️  YouTube API error: {e}")
            return self._mock_search(query, limit)
    
    def _parse_response(self, data: dict) -> List[Dict[str, Any]]:
        """Parse YouTube API response"""
        courses = []
        for item in data.get("items", [])[:10]:
            snippet = item.get("snippet", {})
            playlist_id = item.get("id", {}).get("playlistId", "")
            
            courses.append({
                "title": snippet.get("title", "N/A"),
                "provider": "YouTube",
                "instructor": snippet.get("channelTitle", "N/A"),
                "rating": 4.4,
                "students": 0,
                "duration": "10 hours",
                "level": "Beginner",
                "price": "Free",
                "url": f"https://youtube.com/playlist?list={playlist_id}",
                "skills": []
            })
        return courses
    
    def _mock_search(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """Mock search results"""
        return [{
            "title": f"{query} Full Course",
            "provider": "YouTube",
            "instructor": "Tech Channel",
            "rating": 4.4,
            "students": 0,
            "duration": "10 hours",
            "level": "Beginner",
            "price": "Free",
            "url": f"https://youtube.com/playlist/{query.lower().replace(' ', '-')}",
            "skills": [query]
        } for _ in range(min(limit, 2))]

