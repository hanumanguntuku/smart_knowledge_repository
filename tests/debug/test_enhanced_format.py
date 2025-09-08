#!/usr/bin/env python3
"""Test the enhanced Streamlit image selection logic."""

from src.storage.storage_manager import StorageManager
from src.search.search_engine import SearchEngine
from src.ai.scope_chatbot import ScopeAwareChatbot
import json
import os

def test_enhanced_streamlit_format():
    """Test the enhanced image selection for Streamlit"""
    se = SearchEngine()
    sm = StorageManager()
    cb = ScopeAwareChatbot(sm, se)
    
    prompt = "Who is the CEO of Amzur?"
    print(f"🔤 Testing prompt: {prompt}")
    
    response = cb.process_query(prompt)
    
    # Extract images using the ENHANCED Streamlit logic
    print("\n🖼️ Extracting images with enhanced selection...")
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
                # Add first 3 images from each source, prioritizing different types
                added_images = []
                
                # First, try to add profile/CEO images
                for img in source_images:
                    if img.get('image_type') == 'photo' and 'nemani' in img.get('src', '').lower():
                        streamlit_img = {
                            'cached_path': img.get('local_path'),
                            'src': img.get('src'),
                            'alt_text': img.get('alt', 'CEO Photo'),
                            'image_type': img.get('image_type', 'unknown')
                        }
                        added_images.append(streamlit_img)
                        print(f"🎯 Found CEO photo: {img.get('src')}")
                        break
                
                # Then add other images (logos, etc.)
                for img in source_images[:3]:
                    if len(added_images) >= 3:
                        break
                    # Convert to Streamlit expected format
                    streamlit_img = {
                        'cached_path': img.get('local_path'),
                        'src': img.get('src'),
                        'alt_text': img.get('alt', 'Image'),
                        'image_type': img.get('image_type', 'unknown')
                    }
                    # Avoid duplicates
                    if streamlit_img not in added_images:
                        added_images.append(streamlit_img)
                
                images.extend(added_images)
    
    print(f"✅ Extracted {len(images)} images with enhanced selection")
    
    # Test each image for Streamlit display compatibility
    for i, img_info in enumerate(images):
        print(f"\n📷 Image {i+1} ({img_info.get('image_type', 'unknown')}):")
        print(f"  alt_text: {img_info.get('alt_text')}")
        print(f"  cached_path: {img_info.get('cached_path')}")
        print(f"  src: {img_info.get('src')}")
        
        # Test Streamlit display logic
        if img_info.get('cached_path') and os.path.exists(img_info['cached_path']):
            print(f"  ✅ Will display from cache")
        elif img_info.get('src'):
            print(f"  ✅ Will display from URL")
        else:
            print(f"  ❌ No valid source for display")

if __name__ == "__main__":
    test_enhanced_streamlit_format()
