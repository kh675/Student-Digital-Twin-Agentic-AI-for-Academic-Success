"""
Course Provider API Wrappers
Structured API integrations for all course providers
"""
from .coursera_provider import CourseraProvider
from .udemy_provider import UdemyProvider
from .edx_provider import EdXProvider
from .kaggle_provider import KaggleProvider
from .youtube_provider import YouTubeProvider

__all__ = [
    'CourseraProvider',
    'UdemyProvider',
    'EdXProvider',
    'KaggleProvider',
    'YouTubeProvider'
]

