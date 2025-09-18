# 🧪 Watson RAG Assistant - Testing Guide

This guide provides comprehensive testing approaches for the Watson RAG Assistant project, from basic functionality to full system testing.

## 📋 Testing Overview

### Test Levels
1. **Basic Functionality Tests** - Core components without dependencies
2. **Integration Tests** - API endpoints and document processing
3. **End-to-End Tests** - Full system with Watson integration
4. **Performance Tests** - Load testing and optimization
5. **Docker Tests** - Container deployment testing

## 🚀 Quick Start Testing

### 1. Basic Functionality Test (No Dependencies)

```bash
# Run basic structure and configuration tests
python test_basic.py
```

This tests:
- ✅ Project directory structure
- ✅ Configuration management
- ✅ PDF processing capabilities
- ✅ Flask app creation
- ✅ Module imports

### 2. Manual UI Testing

```bash
# Start the application (requires Watson credentials)
python run.py

# Or start without Watson integration (limited functionality)
WATSONX_API_KEY=test WATSONX_PROJECT_ID=test python run.py
```

Then open http://localhost:5000 and test:
- ✅ Web interface loads
- ✅ Document upload interface
- ✅ Chat interface
- ✅ System status indicators

## 🔧 Detailed Testing Procedures

### Testing Without Watson Credentials

If you don't have Watson credentials yet, you can still test most functionality:

```bash
# Test document processing only
python -c "
import sys
sys.path.append('.')
from app.config import Config
config = Config()
print(f'✅ Configuration loaded: {config.CHUNK_SIZE} chunk size')

# Test PDF processing
import PyPDF2, pdfplumber
print('✅ PDF libraries available')

# Test basic Flask
from flask import Flask
app = Flask(__name__)
print('✅ Flask working')
"
```

### Testing With Watson Credentials

1. **Setup Watson Credentials:**
   ```bash
   cp config.env.example .env
   # Edit .env with your Watson credentials:
   # WATSONX_API_KEY=your_key_here
   # WATSONX_PROJECT_ID=your_project_id
   ```

2. **Test Watson Connection:**
   ```bash
   python -c "
   from app.config import Config
   from app.watsonx_client import WatsonxClient
   
   try:
       config = Config()
       config.validate_config()
       client = WatsonxClient()
       print('✅ Watson credentials valid')
       print(f'✅ Using model: {config.WATSONX_MODEL_ID}')
   except Exception as e:
       print(f'❌ Watson setup issue: {e}')
   "
   ```

3. **Full System Test:**
   ```bash
   # Start the application
   python run.py
   
   # In another terminal, test the API
   curl http://localhost:5000/api/health
   ```

## 🐳 Docker Testing

### Build and Test Container

```bash
# Build the Docker image
docker build -t watson-rag-assistant .

# Test container startup
docker run -d --name test-rag -p 5000:5000 \
  -e WATSONX_API_KEY=test \
  -e WATSONX_PROJECT_ID=test \
  watson-rag-assistant

# Check container health
docker logs test-rag

# Clean up
docker stop test-rag
docker rm test-rag
```

### Docker Compose Testing

```bash
# Test with Docker Compose
docker-compose up --build -d

# Check all services
docker-compose ps

# View logs
docker-compose logs

# Clean up
docker-compose down
```

## 📊 API Testing

### Health Check Test
```bash
curl -X GET http://localhost:5000/api/health
```

Expected response:
```json
{
  "status": "healthy",
  "vector_db_loaded": false,
  "watsonx_connected": true
}
```

### Document Ingestion Test
```bash
curl -X POST http://localhost:5000/api/ingest \
  -H "Content-Type: application/json" \
  -d '{"documents_dir": "./documents"}'
```

### Query Test
```bash
curl -X POST http://localhost:5000/api/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What are the main features?"}'
```

## 📈 Performance Testing

### Load Testing with curl

```bash
# Simple load test
for i in {1..10}; do
  curl -X GET http://localhost:5000/api/health &
done
wait
echo "Load test completed"
```

### Memory Usage Testing

```bash
# Monitor memory during document processing
python -c "
import psutil
import os
print(f'Memory before: {psutil.Process(os.getpid()).memory_info().rss / 1024 / 1024:.1f} MB')

# Add your processing code here

print(f'Memory after: {psutil.Process(os.getpid()).memory_info().rss / 1024 / 1024:.1f} MB')
"
```

## 🔍 Debugging and Troubleshooting

### Common Issues and Solutions

#### 1. Dependency Conflicts
```bash
# Create fresh environment
python -m venv test_env
source test_env/bin/activate  # or test_env\Scripts\activate on Windows

# Install minimal dependencies
pip install flask pdfplumber PyPDF2
```

#### 2. Watson Connection Issues
```bash
# Test network connectivity
curl -I https://us-south.ml.cloud.ibm.com

# Validate credentials format
python -c "
import os
from dotenv import load_dotenv
load_dotenv()
print(f'API Key: {os.getenv(\"WATSONX_API_KEY\", \"Not set\")[:10]}...')
print(f'Project ID: {os.getenv(\"WATSONX_PROJECT_ID\", \"Not set\")}')
"
```

#### 3. PDF Processing Issues
```bash
# Test PDF files individually
python -c "
import pdfplumber
with pdfplumber.open('./documents/watson_rag_demo.pdf') as pdf:
    text = pdf.pages[0].extract_text()
    print(f'Extracted {len(text)} characters')
    print(f'Sample: {text[:100]}...')
"
```

## 📝 Test Results Documentation

### Expected Test Results

#### Basic Tests ✅
- Directory structure: PASS
- Module imports: PASS  
- Configuration: PASS
- PDF processing: PASS
- Flask app: PASS

#### Integration Tests ✅
- API endpoints accessible: PASS
- Health check returns JSON: PASS
- Document ingestion endpoint exists: PASS
- Query endpoint exists: PASS

#### End-to-End Tests (with Watson) ✅
- Watson connection: PASS
- Document processing: PASS
- Vector database creation: PASS
- Query processing: PASS
- Response generation: PASS

## 🎯 Evaluation Testing

### Using the Evaluation Notebook

```bash
# Start Jupyter
jupyter notebook notebooks/evaluation_and_prompt_engineering.ipynb
```

The notebook provides:
- 📊 Document processing metrics
- 🔍 Retrieval quality assessment
- 🤖 Response quality evaluation
- 🧪 A/B testing framework
- 📈 Performance dashboards

### Key Metrics to Monitor

1. **Retrieval Accuracy**: >85% target (similarity > 0.5)
2. **Response Quality**: Keyword coverage, completeness
3. **System Performance**: Response time < 3 seconds
4. **Memory Usage**: < 2GB for 100 documents
5. **Error Rate**: < 5% for valid queries

## 🚀 Continuous Testing

### Automated Testing Script

```bash
#!/bin/bash
# automated_test.sh

echo "🧪 Running Watson RAG Assistant Tests..."

# Basic tests
echo "Running basic tests..."
python test_basic.py || exit 1

# Start application in background
echo "Starting application..."
python run.py &
APP_PID=$!
sleep 10

# API tests
echo "Testing API endpoints..."
curl -f http://localhost:5000/api/health || echo "Health check failed"

# Cleanup
kill $APP_PID
echo "✅ Testing completed"
```

### GitHub Actions (CI/CD)

```yaml
# .github/workflows/test.yml
name: Test Watson RAG Assistant

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.11
    - name: Install dependencies
      run: |
        pip install flask pdfplumber PyPDF2
    - name: Run basic tests
      run: python test_basic.py
```

## 📞 Getting Help

### Test Failure Troubleshooting

1. **Check logs**: Look for error messages in console output
2. **Verify environment**: Ensure Python 3.11+ and required packages
3. **Test incrementally**: Start with basic tests, then add complexity
4. **Check documentation**: Review README.md and API documentation
5. **Contact support**: Use GitHub issues for specific problems

### Performance Issues

1. **Monitor resources**: Use `htop` or Task Manager
2. **Check document sizes**: Large PDFs may cause memory issues
3. **Tune parameters**: Adjust chunk sizes and batch processing
4. **Scale horizontally**: Use Docker containers for load distribution

---

**Remember**: Start with basic tests and gradually increase complexity. The system is designed to be testable at multiple levels, so you can validate functionality even without full Watson integration! 🎯
