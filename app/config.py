"""
Configuration management for Watson RAG Assistant
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Base configuration class"""
    
    # IBM Watson Configuration
    WATSONX_API_KEY = os.getenv('WATSONX_API_KEY')
    WATSONX_URL = os.getenv('WATSONX_URL', 'https://us-south.ml.cloud.ibm.com')
    WATSONX_PROJECT_ID = os.getenv('WATSONX_PROJECT_ID')
    
    # Model Configuration
    WATSONX_MODEL_ID = os.getenv('WATSONX_MODEL_ID', 'ibm/granite-13b-chat-v2')
    MAX_NEW_TOKENS = int(os.getenv('MAX_NEW_TOKENS', 512))
    MIN_NEW_TOKENS = int(os.getenv('MIN_NEW_TOKENS', 1))
    DECODING_METHOD = os.getenv('DECODING_METHOD', 'greedy')
    TEMPERATURE = float(os.getenv('TEMPERATURE', 0.1))
    
    # Vector Database Configuration
    VECTOR_DB_PATH = os.getenv('VECTOR_DB_PATH', './data/vector_db')
    CHUNK_SIZE = int(os.getenv('CHUNK_SIZE', 1000))
    CHUNK_OVERLAP = int(os.getenv('CHUNK_OVERLAP', 200))
    
    # Flask Configuration
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    FLASK_PORT = int(os.getenv('FLASK_PORT', 5000))
    
    # Security
    SECRET_KEY = os.getenv('SECRET_KEY', 'watson-rag-demo-key-change-in-production')
    
    @classmethod
    def validate_config(cls):
        """Validate that required configuration is present"""
        required_vars = [
            'WATSONX_API_KEY',
            'WATSONX_PROJECT_ID'
        ]
        
        missing_vars = []
        for var in required_vars:
            if not getattr(cls, var):
                missing_vars.append(var)
        
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")
        
        return True
