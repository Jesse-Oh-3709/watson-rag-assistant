"""
Flask application for Watson RAG Assistant
"""

import os
import logging
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS

from .config import Config
from .document_processor import DocumentProcessor
from .watsonx_client import WatsonxClient, CustomRetriever

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_app():
    """Create and configure the Flask application"""
    app = Flask(__name__, 
                template_folder='../templates',
                static_folder='../static')
    
    # Configure CORS
    CORS(app)
    
    # Load configuration
    config = Config()
    app.config.from_object(config)
    
    # Initialize components
    document_processor = DocumentProcessor()
    watsonx_client = WatsonxClient()
    
    # Global variables to store the RAG components
    rag_chain = None
    vector_db_loaded = False
    
    def initialize_rag_system():
        """Initialize the RAG system with vector database"""
        nonlocal rag_chain, vector_db_loaded
        
        try:
            # Check if vector database exists
            if os.path.exists(config.VECTOR_DB_PATH):
                logger.info("Loading existing vector database...")
                index, documents, embeddings = document_processor.load_vector_database(config.VECTOR_DB_PATH)
                
                # Create retriever
                retriever = CustomRetriever(document_processor, index, documents, k=5)
                
                # Create RAG chain
                rag_chain = watsonx_client.create_rag_chain(retriever)
                vector_db_loaded = True
                
                logger.info("RAG system initialized successfully")
                return True
            else:
                logger.warning(f"Vector database not found at {config.VECTOR_DB_PATH}")
                return False
                
        except Exception as e:
            logger.error(f"Error initializing RAG system: {str(e)}")
            return False
    
    @app.route('/')
    def index():
        """Main page"""
        return render_template('index.html')
    
    @app.route('/api/health', methods=['GET'])
    def health_check():
        """Health check endpoint"""
        return jsonify({
            "status": "healthy",
            "vector_db_loaded": vector_db_loaded,
            "watsonx_connected": watsonx_client.test_connection()
        })
    
    @app.route('/api/ingest', methods=['POST'])
    def ingest_documents():
        """Ingest PDF documents and create vector database"""
        try:
            documents_dir = request.json.get('documents_dir', './documents')
            
            if not os.path.exists(documents_dir):
                return jsonify({
                    "success": False,
                    "error": f"Documents directory not found: {documents_dir}"
                }), 400
            
            logger.info(f"Starting document ingestion from {documents_dir}")
            
            # Process documents
            documents = document_processor.process_documents(documents_dir)
            
            if not documents:
                return jsonify({
                    "success": False,
                    "error": "No documents were processed"
                }), 400
            
            # Create embeddings and FAISS index
            index, documents, embeddings = document_processor.create_embeddings(documents)
            
            # Save vector database
            document_processor.save_vector_database(index, documents, embeddings, config.VECTOR_DB_PATH)
            
            # Initialize RAG system with new data
            initialize_rag_system()
            
            return jsonify({
                "success": True,
                "message": f"Successfully ingested {len(documents)} document chunks",
                "documents_processed": len(set([doc.metadata['filename'] for doc in documents]))
            })
            
        except Exception as e:
            logger.error(f"Error during document ingestion: {str(e)}")
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    
    @app.route('/api/query', methods=['POST'])
    def query_documents():
        """Query the RAG system"""
        try:
            if not vector_db_loaded or rag_chain is None:
                return jsonify({
                    "success": False,
                    "error": "Vector database not loaded. Please ingest documents first."
                }), 400
            
            data = request.json
            query = data.get('query', '').strip()
            
            if not query:
                return jsonify({
                    "success": False,
                    "error": "Query cannot be empty"
                }), 400
            
            logger.info(f"Processing query: {query}")
            
            # Generate response using RAG chain
            response = watsonx_client.generate_response(query, rag_chain)
            
            return jsonify({
                "success": True,
                "response": response
            })
            
        except Exception as e:
            logger.error(f"Error processing query: {str(e)}")
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    
    @app.route('/api/search', methods=['POST'])
    def search_documents():
        """Search for similar documents without generating response"""
        try:
            if not vector_db_loaded:
                return jsonify({
                    "success": False,
                    "error": "Vector database not loaded. Please ingest documents first."
                }), 400
            
            data = request.json
            query = data.get('query', '').strip()
            k = data.get('k', 5)
            
            if not query:
                return jsonify({
                    "success": False,
                    "error": "Query cannot be empty"
                }), 400
            
            # Get vector database components
            index, documents, embeddings = document_processor.load_vector_database(config.VECTOR_DB_PATH)
            
            # Search for similar documents
            results = document_processor.search_similar_documents(query, index, documents, k)
            
            return jsonify({
                "success": True,
                "results": results
            })
            
        except Exception as e:
            logger.error(f"Error searching documents: {str(e)}")
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    
    # Initialize RAG system on startup
    with app.app_context():
        initialize_rag_system()
    
    return app

def main():
    """Main function to run the Flask app"""
    app = create_app()
    config = Config()
    
    logger.info("Starting Watson RAG Assistant...")
    logger.info(f"Using model: {config.WATSONX_MODEL_ID}")
    logger.info(f"Vector DB path: {config.VECTOR_DB_PATH}")
    
    app.run(
        host='0.0.0.0',
        port=config.FLASK_PORT,
        debug=config.FLASK_DEBUG
    )

if __name__ == '__main__':
    main()
