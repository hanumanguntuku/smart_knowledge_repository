#!/usr/bin/env python3
"""
Test Image-Aware Scraper
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.crawlers.image_aware_scraper import ImageAwareWebScraper

def test_image_scraper():
    """Test the image-aware scraper"""
    
    print("🧪 TESTING IMAGE-AWARE SCRAPER")
    print("=" * 50)
    
    try:
        scraper = ImageAwareWebScraper()
        
        # Test scraping the CEO page specifically
        print("📡 Scraping Amzur CEO page...")
        documents = scraper.scrape_website_sync(
            "https://amzur.com/leadership/bala-nemani/", 
            max_depth=1, 
            max_pages=1
        )
        
        print(f"✅ Scraped {len(documents)} documents")
        
        for doc in documents:
            print(f"\n📄 Document: {doc.title}")
            print(f"🔗 URL: {doc.url}")
            print(f"📝 Content length: {len(doc.content)} chars")
            
            # Check metadata for images
            if hasattr(doc, 'metadata') and doc.metadata:
                image_count = doc.metadata.get('image_count', 0)
                profile_images = doc.metadata.get('profile_images', 0)
                images = doc.metadata.get('images', [])
                
                print(f"🖼️ Total images: {image_count}")
                print(f"👤 Profile images: {profile_images}")
                
                if images:
                    print("📷 Image details:")
                    for i, img in enumerate(images[:3]):  # Show first 3
                        print(f"  {i+1}. {img.get('alt_text', 'No alt text')}")
                        print(f"     Type: {img.get('image_type', 'unknown')}")
                        if img.get('cached_path'):
                            print(f"     Cached: {img['cached_path']}")
                        print(f"     URL: {img.get('src', 'No URL')}")
                else:
                    print("❌ No images found in metadata")
            else:
                print("❌ No metadata found")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_image_scraper()
