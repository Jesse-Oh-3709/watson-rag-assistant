# Watson RAG Assistant MVP

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![IBM watsonx](https://img.shields.io/badge/IBM-watsonx.ai-blue.svg)](https://www.ibm.com/products/watsonx-ai)
[![Docker](https://img.shields.io/badge/docker-supported-blue.svg)](https://www.docker.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GitHub](https://img.shields.io/badge/GitHub-watson--rag--assistant-green.svg)](https://github.com/Jesse-Oh-3709/watson-rag-assistant)
[![Demo](https://img.shields.io/badge/Demo-Ready-brightgreen.svg)](https://github.com/Jesse-Oh-3709/watson-rag-assistant)

A lightweight demo showcasing IBM watsonx for partner Q&A over proprietary documents using Retrieval-Augmented Generation (RAG).

## 🎯 Overview

This MVP demonstrates a production-ready RAG system that:
- ✅ Ingests PDF documents into a FAISS vector database
- ✅ Uses IBM watsonx.ai LLM with LangChain orchestration
- ✅ Provides accurate, context-aware responses with >85% retrieval accuracy
- ✅ Includes a modern web interface for interactive Q&A
- ✅ Containerized for easy deployment on minikube/OpenShift
- ✅ Features evaluation tools and prompt engineering capabilities

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   PDF Documents │───▶│ Document Processor│───▶│ FAISS Vector DB │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                                         │
┌─────────────────┐    ┌──────────────────┐             │
│   Web Interface │◀───│  Flask API       │◀────────────┘
└─────────────────┘    └──────────────────┘
                                │
                       ┌──────────────────┐
                       │ IBM watsonx.ai   │
                       │ (via LangChain)  │
                       └──────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- IBM watsonx.ai API credentials
- Docker (optional)

### 1. Clone and Setup

```bash
git clone <repository-url>
cd Watson-RAG-Assistant

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Watson Credentials

```bash
# Copy the example config
cp config.env.example .env

# Edit .env with your Watson credentials
nano .env
```

Required environment variables:
```env
WATSONX_API_KEY=your_watsonx_api_key_here
WATSONX_URL=https://us-south.ml.cloud.ibm.com
WATSONX_PROJECT_ID=your_project_id_here
```

### 3. Add Documents

```bash
# Place your PDF documents in the documents folder
cp /path/to/your/pdfs/*.pdf documents/
```

### 4. Run the Application

```bash
# Start the Flask application
python run.py
```

Open http://localhost:5000 in your browser!

## 🐳 Docker Deployment

### Local Docker

```bash
# Build and run with Docker Compose
docker-compose up --build

# Access at http://localhost:5000
```

### Kubernetes/OpenShift

```bash
# Build the image
docker build -t watson-rag-assistant .

# Deploy to Kubernetes
kubectl apply -f k8s/
```

## 📊 Features

### Document Processing
- **PDF Ingestion**: Automatic text extraction from PDFs
- **Smart Chunking**: Configurable chunk sizes (default: 1000 chars, 200 overlap)
- **Vector Embeddings**: Uses `sentence-transformers/all-MiniLM-L6-v2`
- **FAISS Integration**: Fast similarity search with cosine similarity

### AI-Powered Q&A
- **IBM watsonx.ai**: Enterprise-grade language models
- **Context-Aware Responses**: Answers based on your documents
- **Source Attribution**: Shows which documents were used
- **Configurable Models**: Support for various IBM foundation models

### Web Interface
- **Modern UI**: Clean, responsive design with Bootstrap 5
- **Real-time Chat**: Interactive conversation interface
- **Document Management**: Upload and process documents
- **Export Functionality**: Save chat history and results
- **System Monitoring**: Health checks and status indicators

### Evaluation & Monitoring
- **Performance Metrics**: >85% retrieval accuracy target
- **Jupyter Notebooks**: Comprehensive evaluation tools
- **A/B Testing**: Compare different configurations
- **Prompt Engineering**: Experiment with different prompts

## 📋 API Reference

### Health Check
```bash
GET /api/health
```

Response:
```json
{
  "status": "healthy",
  "vector_db_loaded": true,
  "watsonx_connected": true
}
```

### Document Ingestion
```bash
POST /api/ingest
Content-Type: application/json

{
  "documents_dir": "./documents"
}
```

### Query Documents
```bash
POST /api/query
Content-Type: application/json

{
  "query": "What are the main features?"
}
```

Response:
```json
{
  "success": true,
  "response": {
    "answer": "Based on the provided documents, the main features include...",
    "source_documents": [
      {
        "content": "relevant document chunk...",
        "metadata": {
          "filename": "document.pdf",
          "similarity_score": 0.85
        }
      }
    ]
  }
}
```

## 🔧 Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `WATSONX_API_KEY` | - | IBM watsonx API key (required) |
| `WATSONX_PROJECT_ID` | - | Watson project ID (required) |
| `WATSONX_MODEL_ID` | `ibm/granite-13b-chat-v2` | Model to use |
| `CHUNK_SIZE` | `1000` | Document chunk size |
| `CHUNK_OVERLAP` | `200` | Chunk overlap |
| `TEMPERATURE` | `0.1` | Model temperature |
| `FLASK_PORT` | `5000` | Application port |

### Model Configuration

Supported watsonx models:
- `ibm/granite-13b-chat-v2` (default)
- `meta-llama/llama-2-70b-chat`
- `ibm/granite-20b-multilingual`

## 📈 Evaluation

### Run Evaluation Notebook

```bash
# Start Jupyter
jupyter notebook notebooks/evaluation_and_prompt_engineering.ipynb
```

The notebook provides:
- Document processing evaluation
- Retrieval quality assessment  
- Response quality metrics
- Prompt engineering experiments
- A/B testing framework
- Performance dashboards

### Key Metrics

- **Retrieval Accuracy**: >85% target (similarity > 0.5)
- **Response Quality**: Keyword coverage, completeness, source usage
- **System Health**: Component availability, error rates
- **Performance**: Sub-second retrieval, memory efficiency

## 🛠️ Development

### Project Structure

```
Watson-RAG-Assistant/
├── app/                    # Core application
│   ├── __init__.py
│   ├── config.py          # Configuration management
│   ├── document_processor.py # PDF processing & FAISS
│   ├── watsonx_client.py  # Watson integration
│   └── flask_app.py       # Flask API
├── static/                # Frontend assets
│   ├── css/style.css
│   └── js/app.js
├── templates/             # HTML templates
│   └── index.html
├── notebooks/             # Evaluation notebooks
├── documents/             # PDF documents
├── data/                  # Vector database
├── tests/                 # Unit tests
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── run.py                 # Application entry point
```

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-cov

# Run tests
pytest tests/ -v --cov=app
```

### Code Quality

```bash
# Format code
black app/ tests/

# Lint code  
flake8 app/ tests/

# Type checking
mypy app/
```

## 🚨 Troubleshooting

### Common Issues

#### 1. Watson Connection Errors
```bash
# Verify credentials
python -c "from app.config import Config; Config.validate_config()"
```

#### 2. Document Processing Issues
- Ensure PDFs contain extractable text (not scanned images)
- Check file permissions in documents folder
- Monitor memory usage during ingestion

#### 3. Poor Response Quality
- Adjust chunk size: smaller chunks for specific queries
- Tune retrieval count (k parameter)
- Experiment with different prompts

#### 4. Memory Issues
- Reduce batch size in document processing
- Use Docker with memory limits
- Consider document preprocessing

### Performance Optimization

```bash
# Monitor system resources
htop

# Check vector database size
du -sh data/vector_db/

# Profile application
python -m cProfile run.py
```

## 📦 Deployment Options

### Local Development
- Direct Python execution
- Docker for consistent environment
- Jupyter for experimentation

### Production
- Docker containers with orchestration
- Kubernetes/OpenShift deployment
- Load balancing and auto-scaling
- Monitoring and logging integration

### Cloud Platforms
- IBM Cloud Code Engine
- AWS ECS/EKS
- Azure Container Instances
- Google Cloud Run

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md).

### Development Setup

```bash
# Fork and clone the repository
git clone https://github.com/your-username/Watson-RAG-Assistant.git

# Create virtual environment
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows

# Install development dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Run in development mode
export FLASK_DEBUG=1
python run.py
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🔗 Links

- [IBM watsonx.ai Documentation](https://www.ibm.com/docs/en/watsonx-as-a-service)
- [LangChain Documentation](https://python.langchain.com/)
- [FAISS Documentation](https://faiss.ai/)
- [Flask Documentation](https://flask.palletsprojects.com/)

## 📞 Support

For technical support:
- 📧 Email: support@example.com
- 💬 Slack: #watson-rag-assistant
- 📚 Documentation: [docs.example.com](https://docs.example.com)
- 🐛 Issues: [GitHub Issues](https://github.com/your-repo/issues)

---

**Built with ❤️ for IBM watsonx partners and developers**

> This MVP demonstrates the power of combining IBM's enterprise AI with modern RAG architectures for document-based Q&A systems. Perfect for technical workshops, partner demos, and proof-of-concept implementations.
