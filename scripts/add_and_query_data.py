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

from app.services.vertor_store import VectorStore

def main():
    """Add sample data and query the vector store."""
    
    # Initialize vector store
    print("Initializing vector store...")
    vector_store = VectorStore()
    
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
    
    # Metadata for each document
    metadata = [
        {"topic": "programming", "source": "general_knowledge"},
        {"topic": "web_framework", "source": "general_knowledge"},
        {"topic": "database", "source": "general_knowledge"},
        {"topic": "ai", "source": "general_knowledge"},
        {"topic": "nlp", "source": "general_knowledge"},
        {"topic": "framework", "source": "general_knowledge"},
        {"topic": "vector_search", "source": "general_knowledge"},
        {"topic": "embeddings", "source": "general_knowledge"},
        {"topic": "rag", "source": "general_knowledge"},
        {"topic": "llm", "source": "general_knowledge"}
    ]
    
    # Add documents to vector store
    print(f"\nAdding {len(sample_documents)} documents to vector store...")
    vector_store.add_documents(sample_documents, metadata)
    print(f"✓ Successfully added {len(sample_documents)} documents!")
    
    # Save vector store to disk
    save_path = "data/vector_store"
    print(f"\nSaving vector store to '{save_path}'...")
    os.makedirs(save_path, exist_ok=True)
    vector_store.save(save_path)
    print("✓ Vector store saved successfully!")
    
    # # Test queries
    # test_queries = [
    #     "What is Python?",
    #     "How does RAG work?",
    #     "What is FAISS used for?",
    #     "Tell me about machine learning",
    #     "What are embeddings?"
    # ]
    
    # print("\n" + "="*80)
    # print("QUERYING VECTOR STORE")
    # print("="*80)
    
    # for query in test_queries:
    #     print(f"\n🔍 Query: {query}")
    #     print("-" * 80)
        
    #     results = vector_store.search(query, k=3)
        
    #     if results:
    #         for i, result in enumerate(results, 1):
    #             doc = result["document"]
    #             score = result["score"]
    #             print(f"\n  Result {i} (Distance: {score:.4f}):")
    #             print(f"  Text: {doc['text'][:100]}...")
    #             print(f"  Metadata: {doc.get('metadata', {})}")
    #     else:
    #         print("  No results found.")
    
    # print("\n" + "="*80)
    # print("✓ Querying completed successfully!")
    # print("="*80)

if __name__ == "__main__":
    main()

