from typing import List, Dict, Optional
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.schema import HumanMessage, AIMessage, SystemMessage
from langchain.chains import LLMChain
from langchain.memory import ConversationBufferMemory
import uuid
import json

from app.models import ChatMessage, ReasoningStep
from app.config import get_settings
from app.services.vertor_store import VectorStore
import os


class ChatService:
    """Service for handling chat interactions with reasoning workflows."""
    
    def __init__(self):
        """Initialize chat service with LangChain components."""
        self.settings = get_settings()
        
        # Configure model parameters based on model type
        model_kwargs = {
            "openai_api_key": self.settings.openai_api_key
        }
        
        model_name = self.settings.model_name.lower()
        
        # Get temperature with default if not in settings
        temperature = getattr(self.settings, 'temperature', 0.7)
        
        # O1 models don't support temperature
        if "o1" not in model_name:
            model_kwargs["temperature"] = temperature
        
        # Don't set max_tokens - let the model use its defaults
        # This avoids parameter compatibility issues across different model versions
        
        try:
            self.llm = ChatOpenAI(
                model=self.settings.model_name,
                **model_kwargs
            )
        except Exception as e:
            raise ValueError(f"Failed to initialize ChatOpenAI with model '{self.settings.model_name}': {str(e)}")
        
        # Store conversation histories by session_id
        self.conversations: Dict[str, List[ChatMessage]] = {}
        
        # Initialize vector store for RAG
        self.vector_store = VectorStore()
        vector_store_path = "data/vector_store"
        if os.path.exists(vector_store_path):
            try:
                self.vector_store.load(vector_store_path)
                print(f"✓ Loaded vector store from {vector_store_path}")
            except Exception as e:
                print(f"⚠ Could not load vector store: {e}")
        
        # Reasoning system prompt
        self.reasoning_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a helpful AI assistant with advanced reasoning capabilities.
When answering questions, you should break down your thinking into clear steps:
1. Understanding: What is the user asking?
2. Analysis: What information or reasoning is needed?
3. Solution: Formulate the answer
4. Verification: Check if the answer makes sense

Respond in JSON format with this structure:
{{
    "reasoning_steps": [
        {{"step_number": 1, "description": "Understanding", "result": "..."}},
        {{"step_number": 2, "description": "Analysis", "result": "..."}},
        {{"step_number": 3, "description": "Solution", "result": "..."}}
    ],
    "final_answer": "Your complete answer here"
}}"""),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}")
        ])
        
        # Simple chat prompt (without reasoning)
        self.simple_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a helpful AI assistant. Provide clear and concise answers."),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}")
        ])
    
    def _get_or_create_session(self, session_id: Optional[str] = None) -> str:
        """Get existing session or create new one."""
        if session_id and session_id in self.conversations:
            return session_id
        
        new_session_id = session_id or str(uuid.uuid4())
        self.conversations[new_session_id] = []
        return new_session_id
    
    def _format_chat_history(self, session_id: str) -> List:
        """Format conversation history for LangChain."""
        history = []
        if session_id in self.conversations:
            for msg in self.conversations[session_id]:
                if msg.role == "user":
                    history.append(HumanMessage(content=msg.content))
                elif msg.role == "assistant":
                    history.append(AIMessage(content=msg.content))
                elif msg.role == "system":
                    history.append(SystemMessage(content=msg.content))
        return history
    
    def _get_relevant_context(self, query: str, k: int = 3) -> str:
        """Retrieve relevant context from vector store."""
        if len(self.vector_store.documents) == 0:
            return ""
        
        results = self.vector_store.search(query, k=k)
        if not results:
            return ""
        
        context_parts = []
        for result in results:
            doc_text = result["document"]["text"]
            context_parts.append(doc_text)
        
        return "\n\n".join(context_parts)
    
    async def chat_with_reasoning(
        self, 
        message: str, 
        session_id: Optional[str] = None,
        use_rag: bool = True
    ) -> tuple[str, str, List[ReasoningStep], int]:
        """
        Process chat message with reasoning workflow.
        
        Returns:
            Tuple of (response, session_id, reasoning_steps, tokens_used)
        """
        session_id = self._get_or_create_session(session_id)
        chat_history = self._format_chat_history(session_id)
        
        # Retrieve relevant context if RAG is enabled
        context = ""
        if use_rag:
            context = self._get_relevant_context(message)
        
        # Enhance prompt with context if available
        if context:
            enhanced_message = f"""Context from knowledge base:
{context}

User question: {message}

Please use the provided context to answer the question. If the context doesn't contain relevant information, use your general knowledge."""
        else:
            enhanced_message = message
        
        # Create chain with reasoning prompt
        chain = self.reasoning_prompt | self.llm
        
        # Invoke the chain
        response = await chain.ainvoke({
            "input": enhanced_message,
            "chat_history": chat_history
        })
        
        # Parse reasoning response
        reasoning_steps = []
        final_answer = response.content
        
        try:
            # Try to parse JSON response
            parsed = json.loads(response.content)
            if "reasoning_steps" in parsed:
                reasoning_steps = [
                    ReasoningStep(**step) for step in parsed["reasoning_steps"]
                ]
            if "final_answer" in parsed:
                final_answer = parsed["final_answer"]
        except json.JSONDecodeError:
            # If not JSON, use the whole response as final answer
            pass
        
        # Store in conversation history
        self.conversations[session_id].append(
            ChatMessage(role="user", content=message)
        )
        self.conversations[session_id].append(
            ChatMessage(role="assistant", content=final_answer)
        )
        
        # Estimate tokens (rough estimate)
        tokens_used = len(message.split()) + len(final_answer.split()) * 2
        
        return final_answer, session_id, reasoning_steps, tokens_used
    
    async def chat_simple(
        self, 
        message: str, 
        session_id: Optional[str] = None,
        use_rag: bool = True
    ) -> tuple[str, str, int]:
        """
        Process chat message without reasoning workflow.
        
        Returns:
            Tuple of (response, session_id, tokens_used)
        """
        session_id = self._get_or_create_session(session_id)
        chat_history = self._format_chat_history(session_id)
        
        # Retrieve relevant context if RAG is enabled
        context = ""
        if use_rag:
            context = self._get_relevant_context(message)
        
        # Enhance prompt with context if available
        if context:
            enhanced_message = f"""Context from knowledge base:
{context}

User question: {message}

Please use the provided context to answer the question. If the context doesn't contain relevant information, use your general knowledge."""
        else:
            enhanced_message = message
        
        # Create chain with simple prompt
        chain = self.simple_prompt | self.llm
        
        # Invoke the chain
        response = await chain.ainvoke({
            "input": enhanced_message,
            "chat_history": chat_history
        })
        
        # Store in conversation history
        self.conversations[session_id].append(
            ChatMessage(role="user", content=message)
        )
        self.conversations[session_id].append(
            ChatMessage(role="assistant", content=response.content)
        )
        
        # Estimate tokens
        tokens_used = len(message.split()) + len(response.content.split()) * 2
        
        return response.content, session_id, tokens_used
    
    def get_conversation_history(self, session_id: str) -> List[ChatMessage]:
        """Get conversation history for a session."""
        return self.conversations.get(session_id, [])
    
    def clear_conversation(self, session_id: str) -> bool:
        """Clear conversation history for a session."""
        if session_id in self.conversations:
            del self.conversations[session_id]
            return True
        return False