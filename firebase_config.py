"""
Optimized Firebase Configuration for High Performance
Project: plant-ec218
"""
import os
import logging
import firebase_admin
from firebase_admin import credentials, firestore, storage
from functools import lru_cache
import threading
from contextlib import contextmanager

logger = logging.getLogger(__name__)

# Firebase configuration constants
PROJECT_ID = "plant-ec218"
STORAGE_BUCKET = "plant-ec218.appspot.com"
SERVICE_ACCOUNT_PATH = "serviceAccount.json"

# Performance optimization: Connection pooling and caching
_db_instance = None
_storage_instance = None
_db_lock = threading.Lock()
_storage_lock = threading.Lock()

class OptimizedFirebaseClient:
    """High-performance Firebase client with connection pooling and caching"""
    
    def __init__(self):
        self._initialized = False
        self._db = None
        self._bucket = None
        self._initialize()
    
    def _initialize(self):
        """Initialize Firebase with optimized settings"""
        if not firebase_admin._apps:
            try:
                if os.path.exists(SERVICE_ACCOUNT_PATH):
                    cred = credentials.Certificate(SERVICE_ACCOUNT_PATH)
                    
                    # Initialize with optimized configuration
                    firebase_admin.initialize_app(cred, {
                        'storageBucket': STORAGE_BUCKET,
                        'projectId': PROJECT_ID,
                        # Optimization: Set connection pool size
                        'httpTimeout': 30,
                        'maxRetries': 3
                    })
                    
                    self._initialized = True
                    logger.info(f"Firebase initialized successfully for project: {PROJECT_ID}")
                else:
                    logger.error(f"Service account file not found: {SERVICE_ACCOUNT_PATH}")
                    raise FileNotFoundError(f"Missing {SERVICE_ACCOUNT_PATH}")
                    
            except Exception as e:
                logger.error(f"Firebase initialization failed: {e}")
                raise
    
    @property
    def db(self):
        """Get Firestore client with connection pooling"""
        global _db_instance
        if _db_instance is None:
            with _db_lock:
                if _db_instance is None:
                    if self._initialized:
                        _db_instance = firestore.client()
                        logger.info("Firestore client initialized")
                    else:
                        raise Exception("Firebase not properly initialized")
        return _db_instance
    
    @property
    def bucket(self):
        """Get Storage bucket with connection pooling"""
        global _storage_instance
        if _storage_instance is None:
            with _storage_lock:
                if _storage_instance is None:
                    if self._initialized:
                        _storage_instance = storage.bucket()
                        logger.info("Storage bucket initialized")
                    else:
                        raise Exception("Firebase not properly initialized")
        return _storage_instance
    
    @contextmanager
    def batch_writer(self):
        """Context manager for optimized batch writes"""
        batch = self.db.batch()
        try:
            yield batch
        finally:
            try:
                batch.commit()
                logger.debug("Batch write committed successfully")
            except Exception as e:
                logger.error(f"Batch write failed: {e}")
                raise
    
    @lru_cache(maxsize=1000)
    def get_collection_ref(self, collection_name):
        """Cached collection references for better performance"""
        return self.db.collection(collection_name)
    
    def bulk_insert(self, collection_name, documents, batch_size=500):
        """Optimized bulk insert with batching"""
        collection_ref = self.get_collection_ref(collection_name)
        total_docs = len(documents)
        inserted = 0
        
        for i in range(0, total_docs, batch_size):
            batch_docs = documents[i:i + batch_size]
            
            with self.batch_writer() as batch:
                for doc in batch_docs:
                    doc_ref = collection_ref.document()
                    batch.set(doc_ref, doc)
                    inserted += 1
                    
            logger.debug(f"Inserted batch {i//batch_size + 1}: {len(batch_docs)} documents")
        
        logger.info(f"Bulk insert completed: {inserted}/{total_docs} documents")
        return inserted
    
    def query_with_pagination(self, collection_name, filters=None, order_by=None, 
                            limit=100, start_after=None):
        """Optimized query with pagination"""
        collection_ref = self.get_collection_ref(collection_name)
        query = collection_ref
        
        # Apply filters
        if filters:
            for field, operator, value in filters:
                query = query.where(field, operator, value)
        
        # Apply ordering
        if order_by:
            for field, direction in order_by:
                query = query.order_by(field, direction=direction)
        
        # Apply pagination
        if start_after:
            query = query.start_after(start_after)
        
        query = query.limit(limit)
        
        return query.stream()
    
    def get_stats(self):
        """Get Firebase usage statistics"""
        return {
            'project_id': PROJECT_ID,
            'initialized': self._initialized,
            'db_available': _db_instance is not None,
            'storage_available': _storage_instance is not None
        }

# Global optimized Firebase client instance
firebase_client = None

def get_firebase_client():
    """Get the global Firebase client instance"""
    global firebase_client
    if firebase_client is None:
        firebase_client = OptimizedFirebaseClient()
    return firebase_client

def initialize_firebase():
    """Initialize Firebase with error handling"""
    try:
        client = get_firebase_client()
        logger.info("Firebase client ready for high-performance operations")
        return True
    except Exception as e:
        logger.error(f"Failed to initialize Firebase: {e}")
        return False

# Frontend Firebase configuration
FRONTEND_FIREBASE_CONFIG = {
    "apiKey": "AIzaSyBYY_k5TK-OaQnkc82w-lxJ54bJGqcWZI4",
    "authDomain": "plant-ec218.firebaseapp.com",
    "projectId": PROJECT_ID,
    "storageBucket": STORAGE_BUCKET,
    "messagingSenderId": "451074734549",
    "appId": "1:451074734549:web:abc123def456"
}

# Performance monitoring
class PerformanceMonitor:
    """Monitor Firebase operation performance"""
    
    def __init__(self):
        self.operation_counts = {}
        self.operation_times = {}
    
    def log_operation(self, operation_name, duration):
        """Log operation performance"""
        if operation_name not in self.operation_counts:
            self.operation_counts[operation_name] = 0
            self.operation_times[operation_name] = []
        
        self.operation_counts[operation_name] += 1
        self.operation_times[operation_name].append(duration)
        
        if len(self.operation_times[operation_name]) > 100:
            self.operation_times[operation_name] = self.operation_times[operation_name][-50:]
    
    def get_stats(self):
        """Get performance statistics"""
        stats = {}
        for op_name in self.operation_counts:
            times = self.operation_times[op_name]
            stats[op_name] = {
                'count': self.operation_counts[op_name],
                'avg_time': sum(times) / len(times) if times else 0,
                'min_time': min(times) if times else 0,
                'max_time': max(times) if times else 0
            }
        return stats

# Global performance monitor
performance_monitor = PerformanceMonitor()

def get_performance_stats():
    """Get current performance statistics"""
    return performance_monitor.get_stats()
