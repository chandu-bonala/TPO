#!/usr/bin/env python3
"""
Test Firebase data availability and connection
"""

import os
import json
from datetime import datetime

# Initialize Firebase
import firebase_admin
from firebase_admin import credentials, firestore

def test_firebase_connection():
    """Test Firebase connection and data availability"""
    
    try:
        # Initialize Firebase if not already done
        if not firebase_admin._apps:
            if os.path.exists('serviceAccount.json'):
                cred = credentials.Certificate('serviceAccount.json')
                firebase_admin.initialize_app(cred)
                print("✅ Firebase initialized successfully")
            else:
                print("❌ serviceAccount.json not found")
                return False
        
        # Get Firestore client
        db = firestore.client()
        print("✅ Firestore client created")
        
        # Test connection by getting collection info
        print("\n📊 Testing Firestore connection...")
        
        # Check if student_results collection exists and has data
        collection_ref = db.collection('student_results')
        
        # Get first few documents to test
        print("🔍 Fetching first 5 documents...")
        docs = collection_ref.limit(5).stream()
        
        doc_count = 0
        sample_student = None
        
        for doc in docs:
            doc_count += 1
            data = doc.to_dict()
            if doc_count == 1:
                sample_student = data
            print(f"  📄 Document {doc_count}: {doc.id}")
            student_id = data.get('student_id', 'N/A')
            semester = data.get('semester', 'N/A')
            print(f"    👤 Student ID: {student_id}, Semester: {semester}")
        
        if doc_count == 0:
            print("❌ No documents found in student_results collection!")
            
            # Check what collections exist
            print("\n🔍 Checking available collections...")
            collections = db.collections()
            for collection in collections:
                print(f"  📁 Collection: {collection.id}")
            
            return False
        else:
            print(f"\n✅ Found {doc_count} documents in first batch")
            
            # Get total count (this might be slow for large collections)
            print("📊 Counting total documents...")
            try:
                # Use aggregation query for count (more efficient)
                from google.cloud.firestore_v1.aggregation import AggregationQuery
                
                query = collection_ref
                agg_query = AggregationQuery(query).count()
                results = agg_query.get()
                
                total_count = 0
                for result in results:
                    total_count = result[0].value
                    
                print(f"📈 Total documents in collection: {total_count}")
                
            except Exception as e:
                print(f"⚠️ Could not get total count: {e}")
                # Fallback: estimate by fetching more docs
                print("📊 Estimating count by fetching more documents...")
                all_docs = collection_ref.limit(1000).stream()
                count = sum(1 for _ in all_docs)
                print(f"📈 Found at least {count} documents (limited to 1000)")
        
        # Show sample data structure
        if sample_student:
            print(f"\n📋 Sample student data structure:")
            for key, value in sample_student.items():
                if isinstance(value, list) and len(value) > 2:
                    print(f"  {key}: [{len(value)} items] {type(value).__name__}")
                else:
                    print(f"  {key}: {value}")
        
        return True
        
    except Exception as e:
        print(f"❌ Firebase connection test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_range_query():
    """Test the register number range query that's failing"""
    
    try:
        db = firestore.client()
        
        print("\n🔍 Testing register number range query...")
        
        # Test with the range from the screenshot: 23B81A1201 to 23B81A1288
        start_reg = "23B81A1201"
        end_reg = "23B81A1288"
        
        print(f"📋 Searching for students in range: {start_reg} to {end_reg}")
        
        # Get all students first, then filter (like our updated code)
        print("📊 Fetching all students...")
        all_docs = db.collection('student_results').stream()
        
        all_students = []
        for doc in all_docs:
            student_data = doc.to_dict()
            all_students.append(student_data)
        
        print(f"✅ Fetched {len(all_students)} total students")
        
        # Filter by range
        filtered_students = []
        for student in all_students:
            student_id = (student.get('student_id', '') or student.get('register_number', '')).strip().upper()
            
            if start_reg <= student_id <= end_reg:
                filtered_students.append(student)
                print(f"  ✅ Match: {student_id}")
        
        print(f"\n📈 Range query results:")
        print(f"  📊 Total students: {len(all_students)}")
        print(f"  🎯 Students in range: {len(filtered_students)}")
        
        # Show sample student IDs to understand the pattern
        print(f"\n📋 Sample student IDs (first 10):")
        for i, student in enumerate(all_students[:10]):
            student_id = student.get('student_id', '') or student.get('register_number', '')
            print(f"  {i+1}. {student_id}")
        
        return len(filtered_students) > 0
        
    except Exception as e:
        print(f"❌ Range query test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🔥 Firebase Data Connection Test")
    print("=" * 50)
    
    # Test basic connection
    if test_firebase_connection():
        print("\n" + "=" * 50)
        
        # Test range query
        test_range_query()
    
    print("\n🏁 Test completed")
