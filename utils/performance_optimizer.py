"""
Performance Optimization Module
Features:
- Multi-threading for parallel processing
- Caching recent student results
- Pre-loading models on startup
- Memory optimization
"""
import functools
import threading
from typing import Dict, Any, Optional, Callable
from datetime import datetime, timedelta
from pathlib import Path
import pickle
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import sys


class PerformanceOptimizer:
    """Performance optimization utilities"""
    
    def __init__(self, cache_dir: Optional[Path] = None, cache_ttl_seconds: int = 3600):
        """
        Initialize performance optimizer
        
        Args:
            cache_dir: Directory for cache files
            cache_ttl_seconds: Cache time-to-live in seconds (default 1 hour)
        """
        self.cache_dir = cache_dir or Path("cache")
        self.cache_dir.mkdir(exist_ok=True)
        self.cache_ttl = cache_ttl_seconds
        self.cache = {}
        self.cache_lock = threading.Lock()
        self._preloaded_models = {}
        self._model_lock = threading.Lock()
    
    def cache_result(self, key: str, value: Any, ttl: Optional[int] = None):
        """Cache a result with TTL"""
        ttl = ttl or self.cache_ttl
        expiry = datetime.now() + timedelta(seconds=ttl)
        
        with self.cache_lock:
            self.cache[key] = {
                'value': value,
                'expiry': expiry
            }
    
    def get_cached_result(self, key: str) -> Optional[Any]:
        """Get cached result if not expired"""
        with self.cache_lock:
            if key in self.cache:
                entry = self.cache[key]
                if datetime.now() < entry['expiry']:
                    return entry['value']
                else:
                    # Expired, remove it
                    del self.cache[key]
            return None
    
    def clear_cache(self, key: Optional[str] = None):
        """Clear cache (all or specific key)"""
        with self.cache_lock:
            if key:
                self.cache.pop(key, None)
            else:
                self.cache.clear()
    
    def preload_model(self, model_name: str, loader_func: Callable):
        """Pre-load a model on startup"""
        try:
            with self._model_lock:
                if model_name not in self._preloaded_models:
                    print(f"ðŸ”„ Pre-loading {model_name}...")
                    start = time.time()
                    model = loader_func()
                    elapsed = time.time() - start
                    self._preloaded_models[model_name] = model
                    print(f"âœ… Pre-loaded {model_name} in {elapsed:.2f}s")
        except Exception as e:
            print(f"âš ï¸  Failed to pre-load {model_name}: {e}")
    
    def get_preloaded_model(self, model_name: str) -> Optional[Any]:
        """Get pre-loaded model"""
        with self._model_lock:
            return self._preloaded_models.get(model_name)
    
    @staticmethod
    def parallel_process(
        items: list,
        process_func: Callable,
        max_workers: int = 4,
        desc: str = "Processing"
    ) -> list:
        """
        Process items in parallel using ThreadPoolExecutor
        
        Args:
            items: List of items to process
            process_func: Function to process each item
            max_workers: Maximum number of worker threads
            desc: Description for progress
            
        Returns:
            List of results
        """
        results = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tasks
            future_to_item = {executor.submit(process_func, item): item for item in items}
            
            # Collect results as they complete
            for future in as_completed(future_to_item):
                item = future_to_item[future]
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    print(f"âš ï¸  Error processing {item}: {e}")
                    results.append(None)
        
        return results
    
    def cached_function(self, ttl: Optional[int] = None):
        """
        Decorator to cache function results
        
        Usage:
            @optimizer.cached_function(ttl=1800)
            def expensive_function(arg1, arg2):
                ...
        """
        def decorator(func):
            @functools.wraps(func)
            def wrapper(*args, **kwargs):
                # Create cache key from function name and arguments
                cache_key = f"{func.__name__}_{hash(str(args) + str(sorted(kwargs.items())))}"
                
                # Check cache
                cached = self.get_cached_result(cache_key)
                if cached is not None:
                    return cached
                
                # Execute function
                result = func(*args, **kwargs)
                
                # Cache result
                self.cache_result(cache_key, result, ttl)
                
                return result
            
            return wrapper
        return decorator


# Global optimizer instance
_optimizer = None

def get_optimizer() -> PerformanceOptimizer:
    """Get global optimizer instance"""
    global _optimizer
    if _optimizer is None:
        _optimizer = PerformanceOptimizer()
    return _optimizer


def preload_all_models():
    """Pre-load all models on application startup"""
    optimizer = get_optimizer()
    
    # Pre-load recommender
    try:
        from ai.recommendations.realtime_engine.realtime_recommender import RealtimeRecommender
        optimizer.preload_model("realtime_recommender", lambda: RealtimeRecommender())
    except Exception as e:
        print(f"âš ï¸  Could not pre-load recommender: {e}")
    
    # Pre-load roadmap generator
    try:
        from ai.recommendations.roadmap_generator import CareerRoadmapGenerator
        optimizer.preload_model("roadmap_generator", lambda: CareerRoadmapGenerator())
    except Exception as e:
        print(f"âš ï¸  Could not pre-load roadmap generator: {e}")
    
    # Pre-load course recommender
    try:
        from ai.recommendations.course_recommender_v2 import CourseRecommenderV2
        optimizer.preload_model("course_recommender", lambda: CourseRecommenderV2())
    except Exception as e:
        print(f"âš ï¸  Could not pre-load course recommender: {e}")
    
    print("âœ… Model pre-loading complete")


def batch_process_with_cache(
    items: list,
    process_func: Callable,
    cache_key_func: Optional[Callable] = None,
    max_workers: int = 4
) -> list:
    """
    Process items in parallel with caching
    
    Args:
        items: List of items to process
        process_func: Function to process each item
        cache_key_func: Function to generate cache key from item (optional)
        max_workers: Maximum number of worker threads
        
    Returns:
        List of results
    """
    optimizer = get_optimizer()
    results = []
    
    # Check cache for each item
    cached_results = {}
    items_to_process = []
    
    for item in items:
        if cache_key_func:
            cache_key = cache_key_func(item)
            cached = optimizer.get_cached_result(cache_key)
            if cached is not None:
                cached_results[item] = cached
            else:
                items_to_process.append(item)
        else:
            items_to_process.append(item)
    
    # Process uncached items in parallel
    if items_to_process:
        processed_results = PerformanceOptimizer.parallel_process(
            items_to_process,
            process_func,
            max_workers=max_workers
        )
        
        # Cache results
        for item, result in zip(items_to_process, processed_results):
            if cache_key_func and result is not None:
                cache_key = cache_key_func(item)
                optimizer.cache_result(cache_key, result)
    
    # Combine cached and processed results
    for item in items:
        if item in cached_results:
            results.append(cached_results[item])
        else:
            idx = items_to_process.index(item)
            results.append(processed_results[idx] if idx < len(processed_results) else None)
    
    return results


