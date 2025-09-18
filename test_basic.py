#!/usr/bin/env python3
"""
Basic functionality tests for Watson RAG Assistant
"""

import os
import sys
import traceback

def test_imports():
    """Test that core modules can be imported"""
    print("🧪 Testing module imports...")
    
    try:
        from app.config import Config
        print("✅ Config module imported successfully")
    except Exception as e:
        print(f"❌ Config import failed: {e}")
        return False
    
    try:
        # Test PDF processing without embeddings
        import PyPDF2
        import pdfplumber
        print("✅ PDF processing libraries available")
    except Exception as e:
        print(f"❌ PDF libraries import failed: {e}")
        return False
    
    try:
        from flask import Flask
        print("✅ Flask available")
    except Exception as e:
        print(f"❌ Flask import failed: {e}")
        return False
    
    return True

def test_config():
    """Test configuration management"""
    print("\n🧪 Testing configuration...")
    
    try:
        from app.config import Config
        config = Config()
        
        # Test default values
        assert config.CHUNK_SIZE == 1000
        assert config.CHUNK_OVERLAP == 200
        assert config.FLASK_PORT == 5000
        print("✅ Configuration defaults working")
        
        return True
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        traceback.print_exc()
        return False

def test_pdf_processing():
    """Test basic PDF processing"""
    print("\n🧪 Testing PDF processing...")
    
    try:
        import PyPDF2
        import pdfplumber
        
        # Check if sample PDF exists
        pdf_path = "./documents/watson_rag_demo.pdf"
        if not os.path.exists(pdf_path):
            print(f"⚠️  Sample PDF not found at {pdf_path}")
            return False
        
        # Try to extract text with pdfplumber
        with pdfplumber.open(pdf_path) as pdf:
            text = ""
            for page in pdf.pages[:2]:  # Test first 2 pages
                page_text = page.extract_text()
                if page_text:
                    text += page_text
        
        if text and len(text) > 100:
            print(f"✅ PDF text extraction successful ({len(text)} characters)")
            print(f"📄 Sample text: {text[:100]}...")
            return True
        else:
            print("❌ No text extracted from PDF")
            return False
            
    except Exception as e:
        print(f"❌ PDF processing test failed: {e}")
        traceback.print_exc()
        return False

def test_flask_app():
    """Test Flask app creation"""
    print("\n🧪 Testing Flask app creation...")
    
    try:
        from flask import Flask
        
        # Create a simple test app
        app = Flask(__name__)
        
        @app.route('/test')
        def test_route():
            return {"status": "ok"}
        
        # Test app creation
        with app.test_client() as client:
            response = client.get('/test')
            assert response.status_code == 200
            
        print("✅ Flask app creation successful")
        return True
        
    except Exception as e:
        print(f"❌ Flask app test failed: {e}")
        traceback.print_exc()
        return False

def test_directory_structure():
    """Test that required directories exist"""
    print("\n🧪 Testing directory structure...")
    
    required_dirs = [
        'app',
        'documents', 
        'static',
        'templates',
        'notebooks'
    ]
    
    required_files = [
        'run.py',
        'requirements.txt',
        'README.md',
        'app/__init__.py',
        'app/config.py',
        'templates/index.html'
    ]
    
    all_good = True
    
    for directory in required_dirs:
        if os.path.exists(directory):
            print(f"✅ Directory exists: {directory}")
        else:
            print(f"❌ Directory missing: {directory}")
            all_good = False
    
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ File exists: {file_path}")
        else:
            print(f"❌ File missing: {file_path}")
            all_good = False
    
    return all_good

def run_all_tests():
    """Run all basic tests"""
    print("🚀 Watson RAG Assistant - Basic Functionality Tests")
    print("=" * 60)
    
    tests = [
        ("Directory Structure", test_directory_structure),
        ("Module Imports", test_imports),
        ("Configuration", test_config),
        ("PDF Processing", test_pdf_processing),
        ("Flask App", test_flask_app)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results[test_name] = False
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for result in results.values() if result)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:.<30} {status}")
    
    print("-" * 60)
    print(f"Overall: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("🎉 All basic tests passed! The project structure is ready.")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
    
    return passed == total

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
