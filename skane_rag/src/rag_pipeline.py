import ollama
from config import LLM_MODEL

class RAGPipeline:
    def __init__(self, vector_store):
        self.vector_store = vector_store
        self.chat_history = []  # Simple conversation memory
    
    def build_prompt(self, question, context_chunks):
        """Build the RAG prompt with context and citations"""
        context_text = ""
        
        # Check if we have context chunks
        if not context_chunks or not context_chunks.get('documents') or not context_chunks['documents'][0]:
            context_text = "No relevant context found in the documents."
        else:
            for i, chunk in enumerate(context_chunks['documents'][0]):
                metadata = context_chunks['metadatas'][0][i] if context_chunks.get('metadatas') and context_chunks['metadatas'][0] else {}
                source = metadata.get('source', 'Unknown')
                page = metadata.get('page', 'N/A')
                
                context_text += f"--- Context {i+1} ---\n"
                context_text += f"Source: {source}, Page: {page}\n"
                context_text += f"Content: {chunk}\n\n"
        
        prompt = f"""You are an expert assistant on mobility and transport in Skåne.
Answer the user's question based ONLY on the provided context.
If the answer cannot be found in the context, say "I cannot answer based on the provided documents."

Context:
{context_text}

Chat History:
{self._format_chat_history()}

Question: {question}

Instructions:
- Provide a concise and accurate answer.
- You MUST cite your sources for every claim you make.
- Format citations like: [Source: document_name, Page: page_number]
- If unsure, say you don't know."""
        
        return prompt
    
    def _format_chat_history(self):
        """Format chat history for context"""
        if not self.chat_history:
            return "No previous conversation."
        
        history_text = ""
        for msg in self.chat_history[-4:]:  # Last 4 messages for context
            history_text += f"{msg['role']}: {msg['content']}\n"
        return history_text
    
    def ask_question(self, question):
        """Ask a question and get an answer with citations"""
        # Search for relevant documents
        search_results = self.vector_store.search(question, n_results=4)
        
        # Build prompt
        prompt = self.build_prompt(question, search_results)
        
        # Get LLM response
        try:
            response = ollama.generate(model=LLM_MODEL, prompt=prompt)
            answer = response['response']
        except Exception as e:
            raise Exception(f"Error calling Ollama: {e}. Make sure Ollama is running and the model '{LLM_MODEL}' is installed.")
        
        # Update chat history
        self.chat_history.append({"role": "user", "content": question})
        self.chat_history.append({"role": "assistant", "content": answer})
        
        # Keep only last 10 messages to manage context length
        if len(self.chat_history) > 10:
            self.chat_history = self.chat_history[-10:]
        
        # Extract sources safely
        sources = []
        if search_results and search_results.get('documents') and search_results['documents'][0]:
            if search_results.get('metadatas') and search_results['metadatas'][0]:
                for i in range(len(search_results['documents'][0])):
                    metadata = search_results['metadatas'][0][i] if i < len(search_results['metadatas'][0]) else {}
                    sources.append({
                        "source": metadata.get('source', 'Unknown'),
                        "page": metadata.get('page', 'N/A'),
                        "content": search_results['documents'][0][i][:200] + "..." if i < len(search_results['documents'][0]) else ""
                    })
            else:
                # If no metadata, just use document content
                for i, doc in enumerate(search_results['documents'][0]):
                    sources.append({
                        "source": "Unknown",
                        "page": "N/A",
                        "content": doc[:200] + "..." if doc else ""
                    })
        
        return {
            "answer": answer,
            "sources": sources
        }
    
    def clear_history(self):
        """Clear conversation history"""
        self.chat_history = []
