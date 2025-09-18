"""
Document processing module for PDF ingestion and vector database creation
"""

import os
import logging
from typing import List, Dict, Any
from pathlib import Path

import PyPDF2
import pdfplumber
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.docstore.document import Document
from tqdm import tqdm

from .config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DocumentProcessor:
    """Handles PDF processing and vector database creation"""
    
    def __init__(self):
        self.config = Config()
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.config.CHUNK_SIZE,
            chunk_overlap=self.config.CHUNK_OVERLAP,
            length_function=len,
        )
        
        # Initialize sentence transformer for embeddings
        logger.info("Loading sentence transformer model...")
        self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
        self.embedding_dim = 384  # Dimension for all-MiniLM-L6-v2
        
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF using pdfplumber for better accuracy"""
        try:
            text = ""
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            
            if not text.strip():
                # Fallback to PyPDF2 if pdfplumber fails
                logger.warning(f"pdfplumber failed for {pdf_path}, trying PyPDF2...")
                with open(pdf_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        text += page.extract_text() + "\n"
            
            return text.strip()
            
        except Exception as e:
            logger.error(f"Error extracting text from {pdf_path}: {str(e)}")
            return ""
    
    def process_documents(self, documents_dir: str) -> List[Document]:
        """Process all PDF documents in the directory"""
        documents = []
        pdf_files = list(Path(documents_dir).glob("*.pdf"))
        
        if not pdf_files:
            logger.warning(f"No PDF files found in {documents_dir}")
            return documents
        
        logger.info(f"Processing {len(pdf_files)} PDF files...")
        
        for pdf_file in tqdm(pdf_files, desc="Processing PDFs"):
            try:
                text = self.extract_text_from_pdf(str(pdf_file))
                if text:
                    # Split text into chunks
                    chunks = self.text_splitter.split_text(text)
                    
                    # Create Document objects with metadata
                    for i, chunk in enumerate(chunks):
                        doc = Document(
                            page_content=chunk,
                            metadata={
                                "source": str(pdf_file),
                                "filename": pdf_file.name,
                                "chunk_id": i,
                                "total_chunks": len(chunks)
                            }
                        )
                        documents.append(doc)
                        
                    logger.info(f"Processed {pdf_file.name}: {len(chunks)} chunks")
                else:
                    logger.warning(f"No text extracted from {pdf_file.name}")
                    
            except Exception as e:
                logger.error(f"Error processing {pdf_file.name}: {str(e)}")
        
        logger.info(f"Total documents processed: {len(documents)}")
        return documents
    
    def create_embeddings(self, documents: List[Document]) -> tuple:
        """Create embeddings for documents and return FAISS index"""
        if not documents:
            raise ValueError("No documents to embed")
        
        logger.info("Creating embeddings...")
        texts = [doc.page_content for doc in documents]
        
        # Create embeddings in batches to manage memory
        batch_size = 32
        embeddings = []
        
        for i in tqdm(range(0, len(texts), batch_size), desc="Creating embeddings"):
            batch_texts = texts[i:i + batch_size]
            batch_embeddings = self.embedder.encode(batch_texts, show_progress_bar=False)
            embeddings.extend(batch_embeddings)
        
        embeddings_array = np.array(embeddings).astype('float32')
        
        # Create FAISS index
        logger.info("Building FAISS index...")
        index = faiss.IndexFlatIP(self.embedding_dim)  # Inner product for cosine similarity
        
        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embeddings_array)
        index.add(embeddings_array)
        
        logger.info(f"FAISS index created with {index.ntotal} vectors")
        return index, documents, embeddings_array
    
    def save_vector_database(self, index, documents: List[Document], embeddings: np.ndarray, save_path: str):
        """Save the vector database to disk"""
        os.makedirs(save_path, exist_ok=True)
        
        # Save FAISS index
        index_path = os.path.join(save_path, "faiss_index.index")
        faiss.write_index(index, index_path)
        
        # Save document metadata
        import pickle
        docs_path = os.path.join(save_path, "documents.pkl")
        with open(docs_path, 'wb') as f:
            pickle.dump(documents, f)
        
        # Save embeddings
        embeddings_path = os.path.join(save_path, "embeddings.npy")
        np.save(embeddings_path, embeddings)
        
        logger.info(f"Vector database saved to {save_path}")
    
    def load_vector_database(self, load_path: str) -> tuple:
        """Load the vector database from disk"""
        try:
            # Load FAISS index
            index_path = os.path.join(load_path, "faiss_index.index")
            index = faiss.read_index(index_path)
            
            # Load document metadata
            import pickle
            docs_path = os.path.join(load_path, "documents.pkl")
            with open(docs_path, 'rb') as f:
                documents = pickle.load(f)
            
            # Load embeddings
            embeddings_path = os.path.join(load_path, "embeddings.npy")
            embeddings = np.load(embeddings_path)
            
            logger.info(f"Vector database loaded from {load_path}")
            return index, documents, embeddings
            
        except Exception as e:
            logger.error(f"Error loading vector database: {str(e)}")
            raise
    
    def search_similar_documents(self, query: str, index, documents: List[Document], k: int = 5) -> List[Dict[str, Any]]:
        """Search for similar documents using the query"""
        try:
            # Create query embedding
            query_embedding = self.embedder.encode([query])
            query_embedding = query_embedding.astype('float32')
            
            # Normalize for cosine similarity
            faiss.normalize_L2(query_embedding)
            
            # Search
            scores, indices = index.search(query_embedding, k)
            
            results = []
            for score, idx in zip(scores[0], indices[0]):
                if idx < len(documents):
                    result = {
                        "content": documents[idx].page_content,
                        "metadata": documents[idx].metadata,
                        "similarity_score": float(score)
                    }
                    results.append(result)
            
            return results
            
        except Exception as e:
            logger.error(f"Error searching documents: {str(e)}")
            return []
