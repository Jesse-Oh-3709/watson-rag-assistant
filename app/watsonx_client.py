"""
IBM watsonx.ai integration module
"""

import logging
from typing import List, Dict, Any, Optional
from ibm_watson_machine_learning import APIClient
from ibm_generative_ai import Client, Credentials
from ibm_generative_ai.extensions.langchain import WatsonxLLM
from langchain.prompts import PromptTemplate
from langchain.chains import RetrievalQA
from langchain.schema import BaseRetriever

from .config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WatsonxClient:
    """Client for IBM watsonx.ai integration"""
    
    def __init__(self):
        self.config = Config()
        self.config.validate_config()
        
        # Initialize Watson Machine Learning client
        self.wml_credentials = {
            "url": self.config.WATSONX_URL,
            "apikey": self.config.WATSONX_API_KEY
        }
        
        self.wml_client = APIClient(self.wml_credentials)
        self.wml_client.set.default_project(self.config.WATSONX_PROJECT_ID)
        
        # Initialize generative AI client
        self.genai_credentials = Credentials(
            api_key=self.config.WATSONX_API_KEY,
            api_endpoint=self.config.WATSONX_URL
        )
        
        self.genai_client = Client(credentials=self.genai_credentials)
        
        # Initialize LLM
        self.llm = self._initialize_llm()
        
    def _initialize_llm(self):
        """Initialize the Watson LLM with configuration"""
        parameters = {
            "decoding_method": self.config.DECODING_METHOD,
            "max_new_tokens": self.config.MAX_NEW_TOKENS,
            "min_new_tokens": self.config.MIN_NEW_TOKENS,
            "temperature": self.config.TEMPERATURE,
            "top_k": 50,
            "top_p": 1.0,
            "repetition_penalty": 1.0
        }
        
        try:
            llm = WatsonxLLM(
                model_id=self.config.WATSONX_MODEL_ID,
                url=self.config.WATSONX_URL,
                apikey=self.config.WATSONX_API_KEY,
                project_id=self.config.WATSONX_PROJECT_ID,
                params=parameters
            )
            
            logger.info(f"Watson LLM initialized with model: {self.config.WATSONX_MODEL_ID}")
            return llm
            
        except Exception as e:
            logger.error(f"Error initializing Watson LLM: {str(e)}")
            raise
    
    def create_rag_chain(self, retriever: BaseRetriever):
        """Create a RAG chain using the retriever and LLM"""
        
        # Define the prompt template for RAG
        prompt_template = """You are a helpful AI assistant that answers questions based on the provided context. 
Use the following pieces of context to answer the question at the end. If you don't know the answer based on the context, just say that you don't know, don't try to make up an answer.

Context:
{context}

Question: {question}

Answer: """

        PROMPT = PromptTemplate(
            template=prompt_template,
            input_variables=["context", "question"]
        )
        
        # Create the RAG chain
        rag_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=retriever,
            return_source_documents=True,
            chain_type_kwargs={"prompt": PROMPT}
        )
        
        logger.info("RAG chain created successfully")
        return rag_chain
    
    def generate_response(self, query: str, rag_chain) -> Dict[str, Any]:
        """Generate response using the RAG chain"""
        try:
            logger.info(f"Generating response for query: {query[:100]}...")
            
            result = rag_chain({"query": query})
            
            response = {
                "answer": result["result"],
                "source_documents": [
                    {
                        "content": doc.page_content,
                        "metadata": doc.metadata
                    }
                    for doc in result["source_documents"]
                ],
                "query": query
            }
            
            logger.info("Response generated successfully")
            return response
            
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            return {
                "answer": f"I apologize, but I encountered an error while processing your question: {str(e)}",
                "source_documents": [],
                "query": query,
                "error": True
            }
    
    def test_connection(self) -> bool:
        """Test the connection to watsonx.ai"""
        try:
            # Simple test to verify connection
            test_prompt = "Hello, this is a test."
            response = self.llm(test_prompt)
            logger.info("Watson connection test successful")
            return True
            
        except Exception as e:
            logger.error(f"Watson connection test failed: {str(e)}")
            return False

class CustomRetriever(BaseRetriever):
    """Custom retriever that uses our FAISS index"""
    
    def __init__(self, document_processor, index, documents, k=5):
        self.document_processor = document_processor
        self.index = index
        self.documents = documents
        self.k = k
    
    def _get_relevant_documents(self, query: str) -> List:
        """Retrieve relevant documents for the query"""
        try:
            results = self.document_processor.search_similar_documents(
                query, self.index, self.documents, self.k
            )
            
            # Convert to LangChain Document format
            from langchain.docstore.document import Document
            docs = []
            for result in results:
                doc = Document(
                    page_content=result["content"],
                    metadata={
                        **result["metadata"],
                        "similarity_score": result["similarity_score"]
                    }
                )
                docs.append(doc)
            
            return docs
            
        except Exception as e:
            logger.error(f"Error retrieving documents: {str(e)}")
            return []
    
    async def aget_relevant_documents(self, query: str) -> List:
        """Async version of get_relevant_documents"""
        return self._get_relevant_documents(query)
