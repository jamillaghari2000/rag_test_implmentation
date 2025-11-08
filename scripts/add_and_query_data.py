#!/usr/bin/env python3
"""
Script to add sample data to the vector store and query it.

Run this script from the project root directory:
    python scripts/add_and_query_data.py
"""

import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from app.services.rag_service import RAGService

def main():
    """Add sample data and query the RAG system."""
    
    # Initialize RAG service
    print("Initializing RAG service...")
    rag_service = RAGService()
    
    # Sample documents about various topics
    sample_documents = [
        "Python is a high-level programming language known for its simplicity and readability. It's widely used in web development, data science, and artificial intelligence.",
        "FastAPI is a modern web framework for building APIs with Python. It's fast, easy to use, and automatically generates API documentation.",
        "Vector databases store data as high-dimensional vectors, enabling efficient similarity search. They're essential for RAG (Retrieval-Augmented Generation) systems.",
        "Machine learning is a subset of artificial intelligence that enables computers to learn from data without being explicitly programmed.",
        "Natural language processing (NLP) is a field of AI that focuses on the interaction between computers and human language. It powers chatbots, translation, and sentiment analysis.",
        "LangChain is a framework for developing applications powered by language models. It provides tools for building RAG applications and agent-based systems.",
        "FAISS (Facebook AI Similarity Search) is a library for efficient similarity search and clustering of dense vectors. It's optimized for large-scale vector operations.",
        "Embeddings are numerical representations of text that capture semantic meaning. Similar texts have similar embedding vectors.",
        "RAG (Retrieval-Augmented Generation) combines information retrieval with language generation, allowing AI to answer questions using external knowledge sources.",
        "OpenAI provides powerful language models like GPT-4 that can understand and generate human-like text for various applications."
    ]
    
    # Add documents to vector store
    print(f"\nAdding {len(sample_documents)} documents to vector store...")
    rag_service.add_documents(sample_documents)
    print(f"✓ Successfully added {len(sample_documents)} documents!")
    
    # Test queries
    test_queries = [
        "What is Python?",
        "How does RAG work?",
        "What is FAISS used for?",
        "Tell me about machine learning",
        "What are embeddings?"
    ]
    
    print("\n" + "="*80)
    print("QUERYING RAG SYSTEM")
    print("="*80)
    
    for query in test_queries:
        print(f"\n🔍 Query: {query}")
        print("-" * 80)
        
        answer = rag_service.query(query)
        print(f"\n💬 Answer:\n{answer}")
    
    print("\n" + "="*80)
    print("✓ Querying completed successfully!")
    print("="*80)

if __name__ == "__main__":
    main()
