#!/usr/bin/env python3
"""
Test Leadership Profile with Image Handling
Tests the complete pipeline: scraping → image extraction → storage → search → AI chatbot
"""

import asyncio
import sys
import os
import json
import logging
from datetime import datetime

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.crawlers.image_aware_scraper import ImageAwareWebScraper
from src.storage.storage_manager import StorageManager
from src.search.search_engine import SearchEngine
from src.ai.scope_chatbot import ScopeAwareChatbot
from src.core.config import config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def test_leadership_profile_pipeline():
    """Test complete pipeline with Amzur CEO profile"""
    
    print("🚀 Testing Leadership Profile Pipeline with Image Handling")
    print("=" * 60)
    
    # Configuration
    target_url = "https://amzur.com/leadership/bala-nemani/"
    test_queries = [
        "Who is Amzur CEO?",
        "Tell me about Bala Nemani",
        "What is Bala Nemani's background?",
        "Leadership team at Amzur"
    ]
    
    # Initialize components
    scraper = ImageAwareWebScraper()
    storage_manager = StorageManager()
    search_engine = SearchEngine()
    chatbot = ScopeAwareChatbot(storage_manager, search_engine)
    
    try:
        # Step 1: Scrape leadership profile with images
        print(f"\n📡 Step 1: Scraping leadership profile from {target_url}")
        print("-" * 50)
        
        documents = await scraper.scrape_website_with_images(
            target_url, 
            max_depth=1, 
            max_pages=3
        )
        
        if not documents:
            print("❌ No documents scraped")
            return
        
        print(f"✅ Scraped {len(documents)} documents")
        
        # Step 2: Store documents with images
        print("\n💾 Step 2: Storing documents with image metadata")
        print("-" * 50)
        
        stored_docs = []
        for doc in documents:
            # Convert scraped document to storage format
            doc_data = {
                'title': doc.title,
                'content': doc.content,
                'url': doc.url,
                'content_type': 'text/html',
                'metadata': doc.metadata,
                'raw_html': doc.raw_html
            }
            
            # Store document
            success, message, doc_id = storage_manager.store_document(doc_data)
            if success and doc_id:
                stored_docs.append((doc_id, doc))
                print(f"✅ Stored: {doc.title} (ID: {doc_id})")
                
                # Store image metadata if present
                if doc.metadata and 'images' in doc.metadata:
                    images_data = doc.metadata['images']
                    if images_data:
                        storage_manager.store_document_images(doc_id, images_data)
                        print(f"   📷 Stored {len(images_data)} images ({doc.metadata.get('profile_images', 0)} profiles)")
            else:
                print(f"⚠️ Storage issue: {message}")
        
        if not stored_docs:
            print("❌ No documents stored successfully")
            return
        
        # Step 3: Test search functionality
        print("\n🔍 Step 3: Testing search with leadership queries")
        print("-" * 50)
        
        for query in test_queries:
            print(f"\n🔎 Query: '{query}'")
            
            # Search for documents
            results = search_engine.search(query, max_results=3)
            
            if results:
                print(f"   📊 Found {len(results)} results:")
                for i, result in enumerate(results, 1):
                    score = result.get('similarity_score', result.get('score', 0.0))
                    print(f"   {i}. {result['title']} (Score: {score:.3f})")
                    print(f"      URL: {result['url']}")
                    if 'snippet' in result:
                        snippet = result['snippet'][:100] + "..." if len(result['snippet']) > 100 else result['snippet']
                        print(f"      Preview: {snippet}")
                    print()
            else:
                print("   ❌ No search results found")
        
        # Step 4: Test AI chatbot responses
        print("\n🤖 Step 4: Testing AI chatbot with leadership context")
        print("-" * 50)
        
        for query in test_queries:
            print(f"\n💬 AI Query: '{query}'")
            
            try:
                response = chatbot.get_response(query)
                print(f"   🤖 Response: {response}")
                
                if len(response) > 100:
                    print("   ✅ Detailed response generated")
                else:
                    print("   ⚠️ Short response - may need more context")
                    
            except Exception as e:
                print(f"   ❌ AI Error: {e}")
        
        # Step 5: Image analysis summary
        print("\n📷 Step 5: Image Analysis Summary")
        print("-" * 50)
        
        total_images = 0
        profile_images = 0
        cached_images = 0
        
        for doc_id, doc in stored_docs:
            if doc.metadata and 'images' in doc.metadata:
                images = doc.metadata['images']
                total_images += len(images)
                
                for img in images:
                    if img.get('image_type') == 'profile':
                        profile_images += 1
                    if img.get('is_critical') or img.get('local_path'):
                        cached_images += 1
        
        print(f"   📊 Total Images: {total_images}")
        print(f"   👤 Profile Images: {profile_images}")
        print(f"   💾 Cached Locally: {cached_images}")
        
        # Check for specific profile information
        print("\n🎯 Step 6: Leadership Profile Detection")
        print("-" * 50)
        
        leadership_found = False
        for doc_id, doc in stored_docs:
            content_lower = doc.content.lower()
            if any(name in content_lower for name in ['bala nemani', 'ceo', 'chief executive']):
                leadership_found = True
                print(f"   ✅ Leadership content detected in: {doc.title}")
                
                # Check for profile images
                if doc.metadata and 'images' in doc.metadata:
                    for img in doc.metadata['images']:
                        if img.get('image_type') == 'profile':
                            print(f"   👤 Profile image found: {img.get('alt', 'No alt text')}")
                            if img.get('analysis_metadata', {}).get('potential_person_name'):
                                name = img['analysis_metadata']['potential_person_name']
                                print(f"      Detected name: {name}")
        
        if not leadership_found:
            print("   ⚠️ No clear leadership content detected")
        
        # Step 7: Final summary
        print("\n📋 Step 7: Pipeline Test Summary")
        print("-" * 50)
        
        print(f"   📄 Documents processed: {len(stored_docs)}")
        print(f"   🖼️ Images extracted: {total_images}")
        print(f"   👤 Profile images: {profile_images}")
        print(f"   💾 Images cached: {cached_images}")
        print(f"   🔍 Search queries tested: {len(test_queries)}")
        print(f"   🤖 AI responses generated: {len(test_queries)}")
        print(f"   🎯 Leadership detection: {'✅' if leadership_found else '❌'}")
        
        # Test image retrieval from database
        print("\n🗃️ Step 8: Testing Image Database Retrieval")
        print("-" * 50)
        
        conn = storage_manager.get_connection()
        with conn:
            cursor = conn.cursor()
        
        cursor.execute("""
            SELECT COUNT(*) as total_images,
                   SUM(CASE WHEN image_type = 'profile' THEN 1 ELSE 0 END) as profile_count,
                   SUM(CASE WHEN is_critical = 1 THEN 1 ELSE 0 END) as critical_count
            FROM document_images
        """)
        
        result = cursor.fetchone()
        if result:
            print(f"   📊 Database images: {result[0]} total, {result[1]} profiles, {result[2]} critical")
        
        print("\n🎉 Leadership Profile Pipeline Test Complete!")
        
    except Exception as e:
        logger.error(f"Pipeline test failed: {e}", exc_info=True)
        print(f"\n❌ Pipeline test failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_leadership_profile_pipeline())
