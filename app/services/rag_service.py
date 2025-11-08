from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
import os

from app.config import get_settings


class RAGService:
    """Simple RAG service using LangChain."""
    
    def __init__(self):
        """Initialize RAG service with LangChain components."""
        self.settings = get_settings()
        
        # Initialize OpenAI LLM
        self.llm = ChatOpenAI(
            model=self.settings.model_name,
            openai_api_key=self.settings.openai_api_key,
            temperature=self.settings.temperature
        )
        
        # Initialize embeddings
        self.embeddings = OpenAIEmbeddings(openai_api_key=self.settings.openai_api_key)
        
        # Load or create vector store
        self.vector_store = None
        self.vector_store_path = "data/vector_store"
        self._load_vector_store()
    
    def _load_vector_store(self):
        """Load vector store from disk or create new one."""
        if os.path.exists(self.vector_store_path):
            try:
                self.vector_store = FAISS.load_local(
                    self.vector_store_path,
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
                print(f"✓ Loaded vector store from {self.vector_store_path}")
            except Exception as e:
                print(f"⚠ Could not load vector store: {e}")
                self.vector_store = None
        else:
            self.vector_store = None
    
    def add_documents(self, texts: list[str]):
        """Add documents to vector store."""
        if not texts:
            return
        
        # Create documents list
        from langchain.schema import Document
        documents = [Document(page_content=text) for text in texts]
        
        if self.vector_store is None:
            # Create new vector store
            self.vector_store = FAISS.from_documents(documents, self.embeddings)
        else:
            # Add to existing vector store
            self.vector_store.add_documents(documents)
        
        # Save to disk
        os.makedirs(self.vector_store_path, exist_ok=True)
        self.vector_store.save_local(self.vector_store_path)
        print(f"✓ Saved vector store to {self.vector_store_path}")
    
    def query(self, question: str) -> str:
        """Query the RAG system and return answer."""
        if self.vector_store is None:
            # No documents in vector store, use LLM directly
            response = self.llm.invoke(question)
            return response.content
        
        # Create retrieval chain
        prompt_template = """Use the following context to answer the question. 
If you don't know the answer based on the context, use your general knowledge.

Context: {context}

Question: {question}

Answer:"""
        
        PROMPT = PromptTemplate(
            template=prompt_template,
            input_variables=["context", "question"]
        )
        
        chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.vector_store.as_retriever(search_kwargs={"k": 3}),
            chain_type_kwargs={"prompt": PROMPT},
            return_source_documents=False
        )
        
        result = chain.invoke({"query": question})
        return result["result"]

