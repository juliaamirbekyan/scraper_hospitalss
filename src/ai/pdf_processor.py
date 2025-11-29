"""
PDF Processor
Artion Medical - Tender Intelligence System

Extracts and processes text from PDF files.
"""

import logging
import os
from typing import Optional, Tuple
import pdfplumber

logger = logging.getLogger(__name__)


class PDFProcessor:
    """Processes PDF documents from tenders."""
    
    def __init__(self, max_pages: int = 10):
        """
        Initialize PDF processor.
        
        Args:
            max_pages: Maximum pages to process
        """
        self.max_pages = max_pages
    
    def extract_text(self, pdf_path: str) -> Optional[str]:
        """
        Extract text from PDF file.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Extracted text or None if error
        """
        try:
            if not os.path.exists(pdf_path):
                logger.warning(f"PDF file not found: {pdf_path}")
                return None
            
            file_size_mb = os.path.getsize(pdf_path) / (1024 * 1024)
            if file_size_mb > 50:
                logger.warning(f"PDF too large ({file_size_mb:.1f}MB), skipping")
                return None
            
            text = ""
            
            with pdfplumber.open(pdf_path) as pdf:
                # Limit pages processed
                pages_to_process = min(len(pdf.pages), self.max_pages)
                
                for page_num, page in enumerate(pdf.pages[:pages_to_process]):
                    try:
                        page_text = page.extract_text()
                        if page_text:
                            text += f"\n--- Page {page_num + 1} ---\n{page_text}"
                    except Exception as e:
                        logger.debug(f"Error extracting page {page_num + 1}: {e}")
                        continue
            
            logger.info(f"Extracted {len(text)} characters from {pdf_path}")
            return text if text else None
            
        except Exception as e:
            logger.error(f"Error extracting PDF text from {pdf_path}: {e}")
            return None
    
    def extract_structured_data(self, pdf_path: str) -> dict:
        """
        Extract structured data from PDF (tables, metadata).
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Dictionary with extracted data
        """
        data = {
            'text': None,
            'tables': [],
            'metadata': {}
        }
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                # Extract metadata
                data['metadata'] = pdf.metadata
                
                # Extract text
                data['text'] = self.extract_text(pdf_path)
                
                # Extract tables
                for page_num, page in enumerate(pdf.pages[:self.max_pages]):
                    try:
                        tables = page.extract_tables()
                        if tables:
                            for table in tables:
                                data['tables'].append({
                                    'page': page_num + 1,
                                    'data': table
                                })
                    except Exception as e:
                        logger.debug(f"Error extracting tables from page {page_num + 1}: {e}")
            
            logger.info(f"Extracted structured data from {pdf_path}: {len(data['tables'])} tables")
            return data
            
        except Exception as e:
            logger.error(f"Error extracting structured data from {pdf_path}: {e}")
            return data
    
    def preprocess_text(self, text: str) -> str:
        """
        Preprocess extracted text for AI processing.
        
        Args:
            text: Raw extracted text
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Remove excessive whitespace
        lines = text.split('\n')
        lines = [line.strip() for line in lines if line.strip()]
        text = '\n'.join(lines)
        
        # Limit to reasonable length
        if len(text) > 10000:
            text = text[:10000]
        
        return text
