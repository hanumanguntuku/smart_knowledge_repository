#!/usr/bin/env python3
"""
Image-Aware Web Scraper with Option C Storage Strategy
Handles image extraction, analysis, and storage with hybrid approach
"""

import os
import re
import json
import asyncio
import hashlib
import requests
from typing import Dict, List, Optional, Tuple
from urllib.parse import urljoin, urlparse
from dataclasses import dataclass, asdict
from datetime import datetime
import logging

# Import existing web scraper
from .web_scraper import WebScraper, ScrapedDocument

logger = logging.getLogger(__name__)

@dataclass
class ImageInfo:
    """Information about an extracted image"""
    src: str
    alt: str
    title: str
    caption: str
    surrounding_context: str
    image_type: str  # 'profile', 'diagram', 'chart', 'photo', 'logo'
    position_in_document: int
    size_hint: str
    is_critical: bool  # Whether to cache locally (Option C strategy)
    local_path: Optional[str] = None
    analysis_metadata: Optional[Dict] = None

class ImageAwareWebScraper(WebScraper):
    """Enhanced web scraper with image extraction and analysis"""
    
    def __init__(self):
        super().__init__()
        self.image_cache_dir = "data/images"
        self.ensure_image_directory()
        
        # Leadership profile indicators for classification
        self.leadership_indicators = [
            'ceo', 'cto', 'cfo', 'president', 'director', 'founder',
            'executive', 'leader', 'head of', 'vice president', 'chief'
        ]
        
        # Critical image patterns (will be cached locally)
        self.critical_image_patterns = [
            'profile', 'headshot', 'team', 'leadership', 'ceo', 'founder',
            'executive', 'board', 'management'
        ]
    
    def ensure_image_directory(self):
        """Ensure image cache directory exists"""
        os.makedirs(self.image_cache_dir, exist_ok=True)
    
    async def scrape_website_with_images(self, start_url: str, max_depth: int = 3, 
                                       max_pages: int = 10) -> List[ScrapedDocument]:
        """Enhanced scraping that includes image extraction"""
        logger.info(f"🖼️ Starting image-aware scraping of {start_url}")
        
        # Use parent scraping functionality
        documents = await self.scrape_website(start_url, max_depth, max_pages)
        
        # Enhance documents with image information
        enhanced_documents = []
        for doc in documents:
            try:
                enhanced_doc = await self._enhance_document_with_images(doc)
                enhanced_documents.append(enhanced_doc)
            except Exception as e:
                logger.error(f"Failed to enhance document {doc.url} with images: {e}")
                enhanced_documents.append(doc)  # Keep original if enhancement fails
        
        return enhanced_documents
    
    def scrape_website_sync(self, start_url: str, max_depth: int = 3, max_pages: int = 10) -> List[ScrapedDocument]:
        """Synchronous wrapper for image-aware scraping (for Streamlit)"""
        import asyncio
        
        try:
            # Simple approach - just run the async method
            return asyncio.run(self.scrape_website_with_images(start_url, max_depth, max_pages))
        except Exception as e:
            logger.error(f"Error in sync image-aware scraping: {e}")
            logger.info("Falling back to regular scraping")
            # Fallback to regular scraping if image enhancement fails
            return asyncio.run(self.scrape_website(start_url, max_depth, max_pages))
    
    async def _enhance_document_with_images(self, document: ScrapedDocument) -> ScrapedDocument:
        """Extract and process images from a scraped document"""
        logger.info(f"📷 Extracting images from {document.url}")
        
        # Parse HTML to extract images
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(document.raw_html, 'html.parser')
        
        # Extract image information
        images = self._extract_images_from_soup(soup, document.url)
        
        # Process and cache critical images
        processed_images = []
        for i, image_info in enumerate(images):
            try:
                # Determine if image is critical and should be cached
                if self._is_critical_image(image_info, document.content):
                    await self._cache_image_locally(image_info)
                
                # Add analysis metadata
                image_info.analysis_metadata = self._analyze_image_context(image_info, document.content)
                
                processed_images.append(image_info)
                
            except Exception as e:
                logger.warning(f"Failed to process image {image_info.src}: {e}")
        
        # Add images to document metadata
        document.metadata = document.metadata or {}
        document.metadata['images'] = [asdict(img) for img in processed_images]
        document.metadata['image_count'] = len(processed_images)
        document.metadata['profile_images'] = len([img for img in processed_images if img.image_type == 'profile'])
        
        logger.info(f"✅ Extracted {len(processed_images)} images ({document.metadata['profile_images']} profiles)")
        
        return document
    
    def _extract_images_from_soup(self, soup, base_url: str) -> List[ImageInfo]:
        """Extract all images from BeautifulSoup object"""
        images = []
        
        for i, img_tag in enumerate(soup.find_all('img')):
            try:
                # Get image source
                src = img_tag.get('src') or img_tag.get('data-src')
                if not src:
                    continue
                
                # Resolve relative URLs
                absolute_src = urljoin(base_url, src)
                
                # Extract image information
                image_info = ImageInfo(
                    src=absolute_src,
                    alt=img_tag.get('alt', '').strip(),
                    title=img_tag.get('title', '').strip(),
                    caption=self._find_image_caption(img_tag),
                    surrounding_context=self._extract_surrounding_text(img_tag),
                    image_type=self._classify_image_type(img_tag, base_url),
                    position_in_document=i,
                    size_hint=f"{img_tag.get('width', 'auto')}x{img_tag.get('height', 'auto')}",
                    is_critical=False  # Will be determined later
                )
                
                images.append(image_info)
                
            except Exception as e:
                logger.warning(f"Failed to extract image info: {e}")
        
        return images
    
    def _find_image_caption(self, img_tag) -> str:
        """Find caption text associated with image"""
        caption_text = ""
        
        # Check for figcaption in parent figure
        figure_parent = img_tag.find_parent('figure')
        if figure_parent:
            figcaption = figure_parent.find('figcaption')
            if figcaption:
                caption_text = figcaption.get_text().strip()
        
        # Check for nearby caption elements
        if not caption_text:
            for sibling in img_tag.find_next_siblings(limit=2):
                if sibling.name in ['p', 'div', 'span'] and any(word in sibling.get_text().lower() 
                                                               for word in ['caption', 'fig', 'image']):
                    caption_text = sibling.get_text().strip()
                    break
        
        return caption_text
    
    def _extract_surrounding_text(self, img_tag) -> str:
        """Extract text context around the image"""
        context_parts = []
        
        # Get text from parent container
        parent = img_tag.find_parent(['div', 'section', 'article', 'figure'])
        if parent:
            context_parts.append(parent.get_text()[:200])
        
        # Get text from previous and next siblings
        for sibling in img_tag.find_previous_siblings('p', limit=2):
            context_parts.append(sibling.get_text()[:100])
        
        for sibling in img_tag.find_next_siblings('p', limit=2):
            context_parts.append(sibling.get_text()[:100])
        
        return " ".join(context_parts).strip()
    
    def _classify_image_type(self, img_tag, base_url: str) -> str:
        """Classify the type of image based on context and attributes"""
        # Get all relevant text
        alt_text = (img_tag.get('alt') or '').lower()
        src_path = (img_tag.get('src') or '').lower()
        class_attr = ' '.join(img_tag.get('class', [])).lower()
        
        combined_text = f"{alt_text} {src_path} {class_attr}"
        
        # Leadership profile detection
        profile_indicators = ['profile', 'headshot', 'bio', 'team', 'leadership', 
                            'ceo', 'founder', 'executive', 'president', 'director']
        if any(indicator in combined_text for indicator in profile_indicators):
            return 'profile'
        
        # Logo detection
        logo_indicators = ['logo', 'brand', 'company', 'header']
        if any(indicator in combined_text for indicator in logo_indicators):
            return 'logo'
        
        # Chart/diagram detection
        chart_indicators = ['chart', 'graph', 'diagram', 'infographic', 'data', 'analytics']
        if any(indicator in combined_text for indicator in chart_indicators):
            return 'chart'
        
        # Check file extension patterns
        if any(ext in src_path for ext in ['.svg', '.png']) and 'icon' in src_path:
            return 'icon'
        
        # Default to photo
        return 'photo'
    
    def _is_critical_image(self, image_info: ImageInfo, document_content: str) -> bool:
        """Determine if image should be cached locally (Option C strategy)"""
        # Always cache profile images
        if image_info.image_type == 'profile':
            return True
        
        # Cache images mentioned in leadership/team context
        context = f"{image_info.alt} {image_info.caption} {image_info.surrounding_context}".lower()
        if any(indicator in context for indicator in self.leadership_indicators):
            return True
        
        # Cache if image is referenced in document content
        if image_info.alt and image_info.alt.lower() in document_content.lower():
            return True
        
        # Cache logos and important diagrams
        if image_info.image_type in ['logo', 'chart'] and len(image_info.surrounding_context) > 50:
            return True
        
        return False
    
    async def _cache_image_locally(self, image_info: ImageInfo) -> bool:
        """Download and cache image locally"""
        try:
            # Create filename from URL and metadata
            parsed_url = urlparse(image_info.src)
            filename = os.path.basename(parsed_url.path) or 'image'
            
            # Add type prefix and ensure extension
            if not filename.endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp')):
                filename += '.jpg'
            
            filename = f"{image_info.image_type}_{filename}"
            
            # Create unique filename to avoid conflicts
            content_hash = hashlib.md5(image_info.src.encode()).hexdigest()[:8]
            filename = f"{content_hash}_{filename}"
            
            local_path = os.path.join(self.image_cache_dir, filename)
            
            # Download image
            response = requests.get(image_info.src, timeout=10, stream=True)
            response.raise_for_status()
            
            with open(local_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            image_info.local_path = local_path
            image_info.is_critical = True
            
            logger.info(f"📁 Cached critical image: {filename}")
            return True
            
        except Exception as e:
            logger.warning(f"Failed to cache image {image_info.src}: {e}")
            return False
    
    def _analyze_image_context(self, image_info: ImageInfo, document_content: str) -> Dict:
        """Analyze image context for metadata"""
        analysis = {
            'extracted_at': datetime.now().isoformat(),
            'context_length': len(image_info.surrounding_context),
            'has_alt_text': bool(image_info.alt),
            'has_caption': bool(image_info.caption),
            'mentioned_in_content': image_info.alt.lower() in document_content.lower() if image_info.alt else False
        }
        
        # Detect names in profile images
        if image_info.image_type == 'profile':
            # Simple name detection from alt text and caption
            text_to_analyze = f"{image_info.alt} {image_info.caption}".strip()
            words = text_to_analyze.split()
            
            # Look for potential names (capitalized words)
            potential_names = [word for word in words if word.istitle() and len(word) > 2]
            if potential_names:
                analysis['potential_person_name'] = ' '.join(potential_names[:2])  # First two capitalized words
        
        return analysis

# Storage integration
class ImageStorageManager:
    """Manages image metadata storage in database"""
    
    def __init__(self, storage_manager):
        self.storage_manager = storage_manager
        self._ensure_image_tables()
    
    def _ensure_image_tables(self):
        """Create image tables if they don't exist"""
        try:
            conn = self.storage_manager.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS document_images (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    document_id INTEGER,
                    image_url TEXT NOT NULL,
                    local_path TEXT,
                    alt_text TEXT,
                    caption TEXT,
                    surrounding_context TEXT,
                    image_type TEXT,
                    position_in_document INTEGER,
                    is_critical BOOLEAN,
                    analysis_metadata TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (document_id) REFERENCES documents (id)
                )
            """)
            
            conn.commit()
            logger.info("✅ Image tables ensured")
            
        except Exception as e:
            logger.error(f"Failed to create image tables: {e}")
    
    def store_document_images(self, document_id: int, images: List[ImageInfo]) -> bool:
        """Store image metadata for a document"""
        try:
            conn = self.storage_manager.get_connection()
            cursor = conn.cursor()
            
            for image in images:
                cursor.execute("""
                    INSERT INTO document_images 
                    (document_id, image_url, local_path, alt_text, caption, 
                     surrounding_context, image_type, position_in_document, 
                     is_critical, analysis_metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    document_id, image.src, image.local_path, image.alt,
                    image.caption, image.surrounding_context, image.image_type,
                    image.position_in_document, image.is_critical,
                    json.dumps(image.analysis_metadata) if image.analysis_metadata else None
                ))
            
            conn.commit()
            logger.info(f"✅ Stored {len(images)} image records for document {document_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to store image data: {e}")
            return False
    
    def get_document_images(self, document_id: int) -> List[Dict]:
        """Retrieve images for a document"""
        try:
            conn = self.storage_manager.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM document_images 
                WHERE document_id = ?
                ORDER BY position_in_document
            """, (document_id,))
            
            results = cursor.fetchall()
            
            images = []
            for row in results:
                image_data = {
                    'id': row[0],
                    'document_id': row[1],
                    'image_url': row[2],
                    'local_path': row[3],
                    'alt_text': row[4],
                    'caption': row[5],
                    'surrounding_context': row[6],
                    'image_type': row[7],
                    'position_in_document': row[8],
                    'is_critical': bool(row[9]),
                    'analysis_metadata': json.loads(row[10]) if row[10] else {},
                    'created_at': row[11]
                }
                images.append(image_data)
            
            return images
            
        except Exception as e:
            logger.error(f"Failed to retrieve image data: {e}")
            return []
    
    def search_images_by_type(self, image_type: str = 'profile') -> List[Dict]:
        """Search for images by type (e.g., profile images)"""
        try:
            conn = self.storage_manager.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT di.*, d.title, d.url as document_url
                FROM document_images di
                JOIN documents d ON di.document_id = d.id
                WHERE di.image_type = ?
                ORDER BY di.created_at DESC
            """, (image_type,))
            
            results = cursor.fetchall()
            
            images = []
            for row in results:
                image_data = {
                    'id': row[0],
                    'document_id': row[1],
                    'image_url': row[2],
                    'local_path': row[3],
                    'alt_text': row[4],
                    'caption': row[5],
                    'surrounding_context': row[6],
                    'image_type': row[7],
                    'analysis_metadata': json.loads(row[10]) if row[10] else {},
                    'document_title': row[12],
                    'document_url': row[13]
                }
                images.append(image_data)
            
            return images
            
        except Exception as e:
            logger.error(f"Failed to search images: {e}")
            return []

if __name__ == "__main__":
    # Test the image-aware scraper
    async def test_image_scraping():
        scraper = ImageAwareWebScraper()
        documents = await scraper.scrape_website_with_images("https://amzur.com/leadership/", max_depth=1, max_pages=3)
        
        for doc in documents:
            print(f"\n📄 Document: {doc.title}")
            print(f"🔗 URL: {doc.url}")
            print(f"🖼️ Images: {doc.metadata.get('image_count', 0)}")
            print(f"👤 Profile Images: {doc.metadata.get('profile_images', 0)}")
    
    asyncio.run(test_image_scraping())
