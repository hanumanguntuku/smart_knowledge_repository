#!/usr/bin/env python3
"""Test the fixed Streamlit image format."""

from src.storage.storage_manager import StorageManager
from src.search.search_engine import SearchEngine
from src.ai.scope_chatbot import ScopeAwareChatbot
import json
import os

def test_streamlit_image_format():
    """Test the corrected image format for Streamlit"""
    se = SearchEngine()
    sm = StorageManager()
    cb = ScopeAwareChatbot(sm, se)
    
    prompt = "Who is the CEO of Amzur?"
    print(f"🔤 Testing prompt: {prompt}")
    
    response = cb.process_query(prompt)
    
    # Extract images using the CORRECTED Streamlit logic
    print("\n🖼️ Extracting images with corrected format...")
    images = []
    for source in response.get('sources', []):
        if isinstance(source, dict) and 'metadata' in source:
            metadata = source.get('metadata', {})
            if isinstance(metadata, str):
                try:
                    metadata = json.loads(metadata)
                except:
                    metadata = {}
            
            # Get images from metadata
            source_images = metadata.get('images', [])
            if source_images:
                # Add first 2 images from each source to avoid clutter
                for img in source_images[:2]:
                    # Convert to Streamlit expected format
                    streamlit_img = {
                        'cached_path': img.get('local_path'),
                        'src': img.get('src'),
                        'alt_text': img.get('alt', 'Image'),
                        'image_type': img.get('image_type', 'unknown')
                    }
                    images.append(streamlit_img)
    
    print(f"✅ Extracted {len(images)} images in Streamlit format")
    
    # Test each image for Streamlit display compatibility
    for i, img_info in enumerate(images):
        print(f"\n📷 Image {i+1}:")
        print(f"  cached_path: {img_info.get('cached_path')}")
        print(f"  src: {img_info.get('src')}")
        print(f"  alt_text: {img_info.get('alt_text')}")
        
        # Test Streamlit display logic
        if img_info.get('cached_path') and os.path.exists(img_info['cached_path']):
            print(f"  ✅ Will display from cache: {img_info['cached_path']}")
        elif img_info.get('src'):
            print(f"  ✅ Will display from URL: {img_info['src']}")
        else:
            print(f"  ❌ No valid source for display")

if __name__ == "__main__":
    test_streamlit_image_format()
