import streamlit as st
from src.vector_store import VectorStore
from src.rag_pipeline import RAGPipeline

@st.cache_resource
def get_vector_store():
    """Cached vector store to avoid reinitializing on every rerun"""
    return VectorStore()

class ChatInterface:
    def __init__(self):
        # Use cached vector store
        self.vector_store = get_vector_store()
        # RAG pipeline is lightweight, create it directly
        self.rag_pipeline = RAGPipeline(self.vector_store)
    
    def initialize_session_state(self):
        """Initialize Streamlit session state"""
        if 'messages' not in st.session_state:
            st.session_state.messages = []
        if 'initialized' not in st.session_state:
            # Check if database has documents
            try:
                count = self.vector_store.collection.count()
                st.session_state.initialized = (count > 0)
                st.session_state.doc_count = count
            except:
                st.session_state.initialized = False
                st.session_state.doc_count = 0
    
    def setup_sidebar(self):
        """Setup the sidebar with controls"""
        with st.sidebar:
            st.title("Skåne Mobility Assistant")
            st.markdown("---")
            
            # Show database status
            try:
                doc_count = self.vector_store.collection.count()
                if doc_count > 0:
                    st.success(f"✅ Database Ready: {doc_count} documents indexed")
                    st.session_state.initialized = True
                    st.session_state.doc_count = doc_count
                else:
                    st.warning("⚠️ Database Empty: No documents found")
                    st.session_state.initialized = False
            except Exception as e:
                st.error(f"Database error: {e}")
                st.session_state.initialized = False
            
            st.markdown("---")
            
            if st.button("🔄 Re-initialize Database"):
                with st.spinner("Processing documents..."):
                    try:
                        doc_count = self.vector_store.initialize_database()
                        if doc_count > 0:
                            st.success(f"Database re-initialized with {doc_count} documents!")
                            st.session_state.initialized = True
                            st.session_state.doc_count = doc_count
                            # Clear cache to refresh
                            get_vector_store.clear()
                            # Recreate RAG pipeline with new vector store
                            self.rag_pipeline = RAGPipeline(self.vector_store)
                            st.rerun()
                        else:
                            st.warning("No documents found. Please add PDF or DOCX files to data/raw_documents/ folder.")
                    except Exception as e:
                        st.error(f"Error initializing database: {e}")
            
            if st.button("🗑️ Clear Chat History"):
                self.rag_pipeline.clear_history()
                st.session_state.messages = []
                st.rerun()
            
            st.markdown("---")
            st.markdown("### About")
            st.info("This assistant answers questions about mobility and transport in Skåne using official documents and research.")
            
            # Show instructions
            if not st.session_state.get('initialized', False):
                st.markdown("### 📋 Instructions")
                st.markdown("""
                1. Add PDF/DOCX files to `data/raw_documents/`
                2. Click "Re-initialize Database"
                3. Start asking questions!
                """)
    
    def run(self):
        """Run the chat interface"""
        st.title("🚗 Skåne Mobility Knowledge Assistant")
        
        self.initialize_session_state()
        self.setup_sidebar()
        
        # Show welcome message if no messages yet
        if not st.session_state.messages:
            st.markdown("""
            ### 👋 Welcome to the Skåne Mobility Knowledge Assistant!
            
            Ask me anything about mobility and transport in Skåne based on the documents in the database.
            
            **Example questions:**
            - How many bus stops are in Skåne?
            - What are the main transport projects in Skåne?
            - Tell me about public transportation in Skåne
            """)
        
        # Display chat messages
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
                
                if message["role"] == "assistant" and "sources" in message and message["sources"]:
                    with st.expander("📚 View Sources"):
                        for source in message["sources"]:
                            st.write(f"**{source['source']}** (Page {source['page']})")
                            st.caption(source['content'])
        
        # Show warning if database is not initialized
        if not st.session_state.get('initialized', False):
            st.warning("⚠️ **Database not initialized!** Please click 'Re-initialize Database' in the sidebar first.")
            # Still allow chat input but show error when they try to use it
        
        # Chat input
        if prompt := st.chat_input("Ask about mobility in Skåne..."):
            # Check if database is initialized
            if not st.session_state.get('initialized', False):
                st.error("❌ Database is not initialized. Please initialize it from the sidebar first.")
            else:
                # Add user message
                st.session_state.messages.append({"role": "user", "content": prompt})
                
                # Get assistant response
                with st.chat_message("assistant"):
                    with st.spinner("🔍 Searching documents and generating answer..."):
                        try:
                            response = self.rag_pipeline.ask_question(prompt)
                            
                            st.markdown(response["answer"])
                            
                            # Show sources
                            if response.get("sources") and len(response["sources"]) > 0:
                                with st.expander("📚 Sources"):
                                    for source in response["sources"]:
                                        st.write(f"**{source['source']}** (Page {source['page']})")
                                        st.caption(source['content'])
                            
                            # Add assistant response to history
                            st.session_state.messages.append({
                                "role": "assistant", 
                                "content": response["answer"],
                                "sources": response.get("sources", [])
                            })
                        except Exception as e:
                            error_msg = f"❌ Error generating response: {str(e)}"
                            st.error(error_msg)
                            st.info("💡 Make sure Ollama is running. You can start it with: `ollama serve`")
                            import traceback
                            with st.expander("🔍 Error Details"):
                                st.code(traceback.format_exc())
                            
                            st.session_state.messages.append({
                                "role": "assistant",
                                "content": error_msg
                            })
