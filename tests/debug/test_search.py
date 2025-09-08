#!/usr/bin/env python3
"""
Test Search Engine
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.search.search_engine import SearchEngine

def test_search():
    """Test search engine"""
    
    print("🔍 TESTING SEARCH ENGINE")
    print("=" * 50)
    
    try:
        search_engine = SearchEngine()
        
        # Test different CEO queries
        queries = [
            "CEO Amzur",
            "Bala Nemani",
            "who is amzur ceo",
            "who is bala nemani"
        ]
        
        for query in queries:
            print(f"\n🔍 Query: '{query}'")
            print("-" * 30)
            
            results = search_engine.search(query, max_results=3)
            print(f"📊 Found {len(results)} results")
            
            for i, result in enumerate(results):
                title = result.get('title', 'No title')
                score = result.get('final_score', 0)
                semantic_score = result.get('semantic_score', 0)
                print(f"  {i+1}. {title[:60]}...")
                print(f"     Final score: {score:.3f}")
                print(f"     Semantic score: {semantic_score:.3f}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_search()
