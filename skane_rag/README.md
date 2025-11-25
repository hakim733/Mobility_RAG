# Skåne RAG - Mobility Knowledge Assistant

A Retrieval-Augmented Generation (RAG) system for answering questions about mobility and transport in Skåne using PDF and DOCX documents.

## Prerequisites

1. **Python 3.8+** installed
2. **Ollama** installed and running
   - Download from: https://ollama.ai
   - Install the Llama3 model: `ollama pull llama3`

## Setup Instructions

### 1. Install Dependencies

```bash
# Navigate to the project directory
cd skane_rag

# Activate virtual environment (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# Install requirements
pip install -r requirements.txt
```

### 2. Install and Setup Ollama

1. Download and install Ollama from https://ollama.ai
2. Pull the Llama3 model:
   ```bash
   ollama pull llama3
   ```
3. Verify Ollama is running:
   ```bash
   ollama list
   ```
   You should see `llama3` in the list.

### 3. Add Documents

Place your PDF or DOCX files in the `data/raw_documents/` folder:
```
skane_rag/
  └── data/
      └── raw_documents/
          ├── document1.pdf
          ├── document2.pdf
          └── document3.docx
```

### 4. Run the Application

```bash
# Make sure you're in the skane_rag directory
cd skane_rag

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Run the Streamlit app
streamlit run main.py
```

The application will open in your browser at `http://localhost:8501`

## Usage

1. **Initialize Database**: Click the "Initialize Database" button in the sidebar to process and index all documents in the `data/raw_documents/` folder.

2. **Ask Questions**: Type your question about mobility in Skåne in the chat input box.

3. **View Sources**: Click on the "📚 Sources" expander to see which documents and pages were used to answer your question.

4. **Clear History**: Click "Clear Chat History" to reset the conversation.

## Troubleshooting

### Ollama Connection Error
- Make sure Ollama is running: `ollama serve`
- Verify the model is installed: `ollama list`
- Check if the model name in `config.py` matches your installed model

### No Documents Found
- Ensure PDF/DOCX files are in `data/raw_documents/` folder
- Check file permissions
- Verify file extensions are `.pdf` or `.docx`

### Import Errors
- Make sure all dependencies are installed: `pip install -r requirements.txt`
- Activate the virtual environment before running
- Check Python version: `python --version` (should be 3.8+)

### ChromaDB Issues
- Delete the `models/chroma_db` folder to reset the database
- Re-initialize the database from the sidebar

## Configuration

Edit `config.py` to customize:
- `CHUNK_SIZE`: Size of text chunks (default: 1000)
- `CHUNK_OVERLAP`: Overlap between chunks (default: 200)
- `MODEL_NAME`: Embedding model (default: "all-MiniLM-L6-v2")
- `LLM_MODEL`: LLM model for Ollama (default: "llama3")

## Project Structure

```
skane_rag/
├── data/
│   └── raw_documents/          # Put your PDFs/DOCX here
├── src/
│   ├── data_processor.py       # Document processing
│   ├── vector_store.py         # Vector database management
│   ├── rag_pipeline.py         # RAG pipeline
│   └── chat_interface.py       # Streamlit UI
├── models/                     # Vector database storage
├── config.py                   # Configuration
├── main.py                     # Entry point
└── requirements.txt            # Dependencies
```

## Requirements

- langchain==0.1.0
- langchain-community==0.0.8
- chromadb==0.4.18
- sentence-transformers==2.2.2
- streamlit==1.28.0
- pypdf2==3.0.1
- python-docx==0.8.11
- ollama==0.1.7

## Notes

- The first time you initialize the database, it may take a while to process documents and generate embeddings.
- The embedding model will be downloaded automatically on first use.
- Make sure you have enough disk space for the vector database and models.

