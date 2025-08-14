"""
Simple Firebase Test
"""
import firebase_admin
from firebase_admin import credentials, firestore

try:
    # Check if Firebase app is already initialized
    if not firebase_admin._apps:
        print("Initializing Firebase...")
        cred = credentials.Certificate("serviceAccount.json")
        firebase_admin.initialize_app(cred, {
            'storageBucket': 'plant-ec218.appspot.com'
        })
        print("Firebase initialized successfully!")
    else:
        print("Firebase already initialized")
    
    # Test Firestore connection
    db = firestore.client()
    print("Firestore client created successfully!")
    
    # Simple test - list collections
    collections = db.collections()
    print("Connected to Firestore successfully!")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
