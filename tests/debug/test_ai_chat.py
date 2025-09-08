#!/usr/bin/env python3
"""
Test AI Chat Issues
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.ai.scope_chatbot import ScopeAwareChatbot
from src.core.database import DatabaseManager
from src.storage.storage_manager import StorageManager
from src.search.search_engine import SearchEngine

def test_ai_chat():
    """Test AI chat responses"""
    
    print("🤖 TESTING AI CHAT ISSUES")
    print("=" * 50)
    
    try:
        # Initialize components (same as Streamlit app)
        storage_manager = StorageManager()
        search_engine = SearchEngine()
        
        # Create enhanced chatbot
        chatbot = ScopeAwareChatbot(storage_manager, search_engine)
        
        # Check if we have any documents
        import sqlite3
        conn = sqlite3.connect('data/knowledge.db')
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM documents")
        doc_count = cursor.fetchone()[0]
        print(f"📄 Documents in database: {doc_count}")
        conn.close()
        
        if doc_count == 0:
            print("❌ No documents found. Please add the CEO page first.")
            return
        
        # Test queries
        test_queries = [
            "who is amzur ceo?",
            "who is bala nemani?",
            "tell me about bala nemani",
            "what is bala nemani's role?"
        ]
        
        for query in test_queries:
            print(f"\n🔍 Testing: '{query}'")
            print("-" * 30)
            
            # Test search first
            search_results = search_engine.search(query, max_results=3)
            print(f"📊 Search results: {len(search_results)}")
            
            if search_results:
                best_score = max([r.get('final_score', 0) for r in search_results])
                print(f"🎯 Best relevance score: {best_score:.3f}")
                
                for i, result in enumerate(search_results):
                    title = result.get('title', 'Unknown')[:50]
                    score = result.get('final_score', 0)
                    print(f"  {i+1}. {title}... (score: {score:.3f})")
            
            # Test AI response
            try:
                response = chatbot.process_query(query)
                ai_response = response.get('response', '')
                sources = response.get('sources', [])
                
                print(f"🤖 AI Response: {ai_response[:100]}...")
                print(f"📚 Sources found: {len(sources)}")
                
                if not ai_response or "I don't have information" in ai_response or "cannot provide an answer" in ai_response:
                    print("❌ AI gave negative response")
                else:
                    print("✅ AI gave positive response")
                    
            except Exception as e:
                print(f"❌ Error in AI response: {e}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_ai_chat()
