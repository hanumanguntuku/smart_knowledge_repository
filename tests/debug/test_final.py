#!/usr/bin/env python3
"""
Test Search and AI with CEO Document
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

def test_search_and_ai():
    """Test search and AI with stored CEO document"""
    
    print("🔍 TESTING SEARCH AND AI")
    print("=" * 40)
    
    try:
        # Test search
        from src.search.search_engine import SearchEngine
        search_engine = SearchEngine()
        
        queries = ["CEO Amzur", "Bala Nemani", "who is amzur ceo"]
        
        for query in queries:
            print(f"\n🔍 Search Query: '{query}'")
            results = search_engine.search(query, max_results=2)
            print(f"📊 Results: {len(results)}")
            
            for i, result in enumerate(results):
                title = result.get('title', 'Unknown')
                score = result.get('final_score', 0)
                print(f"  {i+1}. {title} (score: {score:.3f})")
        
        # Test AI
        print(f"\n🤖 TESTING AI CHATBOT")
        print("-" * 30)
        
        from src.storage.storage_manager import StorageManager
        from src.ai.scope_chatbot import ScopeAwareChatbot
        
        storage_manager = StorageManager()
        chatbot = ScopeAwareChatbot(storage_manager, search_engine)
        
        ai_queries = ["Who is the CEO of Amzur?", "Who is Bala Nemani?"]
        
        for query in ai_queries:
            print(f"\n🤖 AI Query: '{query}'")
            response = chatbot.process_query(query)
            
            ai_text = response.get('response', '')
            sources = response.get('sources', [])
            confidence = response.get('confidence', 0)
            
            print(f"📝 Response: {ai_text[:150]}...")
            print(f"📚 Sources: {len(sources)}")
            print(f"🎯 Confidence: {confidence:.2f}")
            
            # Check for negative responses
            negative_phrases = ["don't have information", "cannot provide", "I am sorry", "not contain"]
            is_negative = any(phrase in ai_text.lower() for phrase in negative_phrases)
            
            if is_negative:
                print("❌ AI gave negative response")
            else:
                print("✅ AI gave positive response")
        
        print("\n🎉 TEST COMPLETE!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_search_and_ai()
