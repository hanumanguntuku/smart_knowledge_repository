#!/usr/bin/env python3
"""
Test Metadata Conversion Issue
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

def test_metadata_conversion():
    """Test where metadata gets lost"""
    
    print("🔧 TESTING METADATA CONVERSION")
    print("=" * 40)
    
    try:
        # Test 1: Storage manager direct
        from src.storage.storage_manager import StorageManager
        storage_manager = StorageManager()
        
        storage_results = storage_manager.search_documents('CEO', limit=1)
        print("📊 Step 1 - Storage Manager:")
        if storage_results:
            metadata = storage_results[0]['metadata']
            print(f"  Type: {type(metadata)}")
            print(f"  Content: {metadata[:100] if isinstance(metadata, str) else str(metadata)[:100]}...")
        
        # Test 2: Search engine fulltext only
        from src.search.search_engine import SearchEngine
        search_engine = SearchEngine()
        
        print("\n📊 Step 2 - Search Engine (fulltext):")
        fulltext_results = search_engine.search('CEO', max_results=1, search_type='fulltext')
        if fulltext_results:
            metadata = fulltext_results[0]['metadata']
            print(f"  Type: {type(metadata)}")
            print(f"  Content: {str(metadata)[:100]}...")
        
        # Test 3: Search engine hybrid
        print("\n📊 Step 3 - Search Engine (hybrid):")
        hybrid_results = search_engine.search('CEO', max_results=1, search_type='hybrid')
        if hybrid_results:
            metadata = hybrid_results[0]['metadata']
            print(f"  Type: {type(metadata)}")
            print(f"  Content: {str(metadata)[:100]}...")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_metadata_conversion()
