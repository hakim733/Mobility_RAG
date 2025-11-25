import os
import PyPDF2
from docx import Document
from config import DATA_PATH, CHUNK_SIZE, CHUNK_OVERLAP

class TextSplitter:
    """Simple text splitter that mimics RecursiveCharacterTextSplitter"""
    def __init__(self, chunk_size=1000, chunk_overlap=200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def create_documents(self, texts):
        """Split text into chunks and create document objects"""
        documents = []
        for text in texts:
            chunks = self._split_text(text)
            for chunk in chunks:
                doc = type('Document', (), {
                    'page_content': chunk,
                    'metadata': {}
                })()
                documents.append(doc)
        return documents
    
    def _split_text(self, text):
        """Split text into overlapping chunks"""
        if len(text) <= self.chunk_size:
            return [text]
        
        chunks = []
        start = 0
        while start < len(text):
            end = start + self.chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            
            # Move start position with overlap
            start = end - self.chunk_overlap
            if start >= len(text):
                break
        
        return chunks

class DataProcessor:
    def __init__(self):
        self.text_splitter = TextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
        )
    
    def extract_text_from_pdf(self, file_path):
        """Extract text from PDF file"""
        text = ""
        with open(file_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            for page_num, page in enumerate(reader.pages):
                text += f"\n--- Page {page_num + 1} ---\n"
                text += page.extract_text()
        return text
    
    def extract_text_from_docx(self, file_path):
        """Extract text from DOCX file"""
        doc = Document(file_path)
        text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        return text
    
    def process_documents(self):
        """Process all documents in data folder"""
        documents = []
        
        # Check if directory exists
        if not os.path.exists(DATA_PATH):
            os.makedirs(DATA_PATH, exist_ok=True)
            return documents
        
        # Get all files in directory
        try:
            files = os.listdir(DATA_PATH)
        except Exception as e:
            print(f"Error reading directory: {e}")
            return documents
        
        for filename in files:
            if filename.endswith('.pdf'):
                try:
                    file_path = os.path.join(DATA_PATH, filename)
                    text = self.extract_text_from_pdf(file_path)
                    docs = self.text_splitter.create_documents([text])
                    
                    # Add metadata
                    for i, doc in enumerate(docs):
                        doc.metadata = {
                            "source": filename,
                            "page": self._extract_page_number(doc.page_content),
                            "doc_type": "official_report"
                        }
                    documents.extend(docs)
                except Exception as e:
                    print(f"Error processing PDF {filename}: {e}")
                    
            elif filename.endswith('.docx'):
                try:
                    file_path = os.path.join(DATA_PATH, filename)
                    text = self.extract_text_from_docx(file_path)
                    docs = self.text_splitter.create_documents([text])
                    
                    for doc in docs:
                        doc.metadata = {
                            "source": filename,
                            "page": 1,  # DOCX doesn't have clear pages
                            "doc_type": "research_paper"
                        }
                    documents.extend(docs)
                except Exception as e:
                    print(f"Error processing DOCX {filename}: {e}")
        
        return documents
    
    def _extract_page_number(self, text):
        """Extract page number from text content"""
        if "--- Page" in text:
            try:
                return int(text.split("--- Page ")[1].split(" ---")[0])
            except:
                return 1
        return 1
