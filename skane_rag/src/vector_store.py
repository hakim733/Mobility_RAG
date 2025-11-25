import chromadb
from sentence_transformers import SentenceTransformer
from src.data_processor import DataProcessor
from config import VECTOR_DB_PATH, MODEL_NAME

class VectorStore:
    def __init__(self):
        self.embedding_model = SentenceTransformer(MODEL_NAME)
        self.client = chromadb.PersistentClient(path=VECTOR_DB_PATH)
        self.collection = self.client.get_or_create_collection("skane_documents")
    
    def get_embedding(self, text):
        """Generate embedding for text"""
        return self.embedding_model.encode(text).tolist()
    
    def add_documents(self, documents):
        """Add documents to vector store"""
        if not documents:
            return
        
        ids = []
        embeddings = []
        metadatas = []
        documents_text = []
        
        import uuid
        for i, doc in enumerate(documents):
            # Use UUID to avoid duplicate ID issues
            ids.append(f"doc_{uuid.uuid4().hex[:8]}_{i}")
            embeddings.append(self.get_embedding(doc.page_content))
            metadatas.append(doc.metadata)
            documents_text.append(doc.page_content)
        
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            metadatas=metadatas,
            documents=documents_text
        )
        print(f"Added {len(documents)} documents to vector store")
    
    def search(self, query, n_results=5):
        """Search for similar documents"""
        try:
            # Check if collection is empty
            count = self.collection.count()
            if count == 0:
                return {
                    'documents': [[]],
                    'metadatas': [[]],
                    'distances': [[]]
                }
            
            query_embedding = self.get_embedding(query)
            
            # Don't request more results than available
            n_results = min(n_results, count)
            
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                include=["metadatas", "documents", "distances"]
            )
            
            return results
        except Exception as e:
            print(f"Error during search: {e}")
            return {
                'documents': [[]],
                'metadatas': [[]],
                'distances': [[]]
            }
    
    def initialize_database(self):
        """Initialize the vector database with documents"""
        processor = DataProcessor()
        documents = processor.process_documents()
        
        if not documents:
            print("No documents found to process. Please add PDF or DOCX files to data/raw_documents/")
            return 0
        
        # Clear existing collection before adding new documents
        try:
            self.client.delete_collection("skane_documents")
        except:
            pass
        self.collection = self.client.get_or_create_collection("skane_documents")
        
        self.add_documents(documents)
        return len(documents)
