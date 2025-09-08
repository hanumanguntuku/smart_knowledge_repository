#!/usr/bin/env python3
"""Test what happens when we manually ad                                           use_container_width=True)
                            elif img_info.get('src'):
                                st.image(img_info['src'], 
                                           caption=img_info.get('alt_text', 'Image'),
                                           use_container_width=True)ges to session state."""

import streamlit as st
import os
from datetime import datetime

def test_manual_image_addition():
    """Manually add images to session state to test display"""
    
    # Simulate what should happen
    test_images = [
        {
            'cached_path': None,
            'src': 'https://amzur.com/wp-content/uploads/2024/09/Bala-Nemani-500x500-1.webp',
            'alt_text': 'CEO Photo',
            'image_type': 'photo'
        },
        {
            'cached_path': 'data/images/baf44fa1_logo_Amzur_white_logo.png',
            'src': 'https://amzur.com/wp-content/uploads/2024/08/Amzur_white_logo.png',
            'alt_text': 'Amzur Technologies',
            'image_type': 'logo'
        }
    ]
    
    # Test message structure
    test_message = {
        'type': 'assistant',
        'content': 'Bala Nemani is the CEO of Amzur Technologies.',
        'sources': [],
        'images': test_images,
        'timestamp': datetime.now().isoformat()
    }
    
    st.title("🧪 Image Display Test")
    
    if st.button("Add Test Message with Images"):
        if 'conversation_history' not in st.session_state:
            st.session_state.conversation_history = []
        
        st.session_state.conversation_history.append(test_message)
        st.success("Test message added!")
        st.rerun()
    
    # Display conversation history (same logic as main app)
    if 'conversation_history' in st.session_state:
        for message in st.session_state.conversation_history:
            if message['type'] == 'assistant':
                st.write("🤖 **Assistant:**")
                st.write(message['content'])
                
                # Show images if available (EXACT same code as main app)
                images = message.get('images', [])
                if images:
                    st.subheader("📷 Related Images")
                    cols = st.columns(min(len(images), 3))  # Max 3 columns
                    for i, img_info in enumerate(images):
                        col_idx = i % 3
                        with cols[col_idx]:
                            try:
                                if img_info.get('cached_path') and os.path.exists(img_info['cached_path']):
                                    st.image(img_info['cached_path'], 
                                           caption=img_info.get('alt_text', 'Image'),
                                           use_column_width=True)
                                elif img_info.get('src'):
                                    st.image(img_info['src'], 
                                           caption=img_info.get('alt_text', 'Image'),
                                           use_column_width=True)
                                else:
                                    st.info(f"🖼️ {img_info.get('alt_text', 'Image')}")
                            except Exception as e:
                                st.error(f"Error loading image: {e}")
                else:
                    st.info("No images in this message")
    
    # Debug info
    st.subheader("🔍 Debug Info")
    if 'conversation_history' in st.session_state:
        st.write(f"Total messages: {len(st.session_state.conversation_history)}")
        for i, msg in enumerate(st.session_state.conversation_history):
            st.write(f"Message {i+1}: {len(msg.get('images', []))} images")
    else:
        st.write("No conversation history")

if __name__ == "__main__":
    test_manual_image_addition()
