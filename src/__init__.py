"""
Content Recommendation System
A Netflix-like recommendation engine using PySpark and TF-IDF
"""

__version__ = "1.0.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

from src.recommendation_engine import ContentRecommendationEngine
from src.utils import DataValidator, PerformanceMonitor, ConfigLoader

__all__ = [
    'ContentRecommendationEngine',
    'DataValidator',
    'PerformanceMonitor',
    'ConfigLoader',
]
