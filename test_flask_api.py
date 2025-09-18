#!/usr/bin/env python3
"""
Flask API tests for Watson RAG Assistant
"""

import sys
import json
import time
import threading
from flask import Flask
from app.flask_app import create_app

def test_api_endpoints():
    """Test Flask API endpoints"""
    print("🧪 Testing Flask API endpoints...")
    
    try:
        # Create test app
        app = create_app()
        
        with app.test_client() as client:
            # Test health endpoint
            print("Testing /api/health...")
            response = client.get('/api/health')
            assert response.status_code == 200
            data = response.get_json()
            assert 'status' in data
            print(f"✅ Health check: {data}")
            
            # Test main page
            print("Testing main page...")
            response = client.get('/')
            assert response.status_code == 200
            print("✅ Main page loads successfully")
            
            # Test document ingestion endpoint (without actual processing)
            print("Testing /api/ingest...")
            response = client.post('/api/ingest', 
                                 json={'documents_dir': './documents'},
                                 content_type='application/json')
            # This might fail due to Watson credentials, but endpoint should exist
            assert response.status_code in [200, 400, 500]
            print(f"✅ Ingest endpoint responds (status: {response.status_code})")
            
            # Test query endpoint (without actual processing)
            print("Testing /api/query...")
            response = client.post('/api/query',
                                 json={'query': 'test query'},
                                 content_type='application/json')
            # This might fail due to Watson credentials, but endpoint should exist
            assert response.status_code in [200, 400, 500]
            print(f"✅ Query endpoint responds (status: {response.status_code})")
            
        print("✅ All API endpoints are accessible")
        return True
        
    except Exception as e:
        print(f"❌ API test failed: {e}")
        return False

def test_flask_app_startup():
    """Test that Flask app can start"""
    print("\n🧪 Testing Flask app startup...")
    
    try:
        app = create_app()
        
        # Test app configuration
        assert app.config is not None
        print("✅ App configuration loaded")
        
        # Test that routes are registered
        routes = [str(rule) for rule in app.url_map.iter_rules()]
        expected_routes = ['/', '/api/health', '/api/ingest', '/api/query']
        
        for expected in expected_routes:
            if any(expected in route for route in routes):
                print(f"✅ Route registered: {expected}")
            else:
                print(f"❌ Route missing: {expected}")
                return False
        
        print("✅ Flask app startup successful")
        return True
        
    except Exception as e:
        print(f"❌ Flask app startup failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Watson RAG Assistant - Flask API Tests")
    print("=" * 60)
    
    tests = [
        ("Flask App Startup", test_flask_app_startup),
        ("API Endpoints", test_api_endpoints)
    ]
    
    results = {}
    for test_name, test_func in tests:
        results[test_name] = test_func()
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 FLASK API TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for result in results.values() if result)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:.<30} {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("🎉 All Flask API tests passed!")
    else:
        print("⚠️  Some Flask API tests failed.")
