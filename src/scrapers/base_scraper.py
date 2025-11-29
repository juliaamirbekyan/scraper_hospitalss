"""
Base Scraper Class
Artion Medical - Tender Intelligence System

Provides common functionality for all scrapers:
- Retry logic with exponential backoff
- User agent rotation
- Error handling & logging
- Request timeout management
"""

import time
import logging
from abc import ABC, abstractmethod
from typing import Dict, List, Optional
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger(__name__)


class BaseScraper(ABC):
    """
    Abstract base class for all scrapers.
    
    Subclasses must implement:
    - fetch_page(url: str) -> str: Fetch raw content
    - parse_content(content: str) -> List[Dict]: Extract structured data
    """
    
    def __init__(
        self,
        timeout: int = 30,
        retries: int = 3,
        retry_delay: int = 5,
        name: str = "Scraper"
    ):
        """
        Initialize base scraper.
        
        Args:
            timeout: Request timeout in seconds
            retries: Maximum retry attempts
            retry_delay: Initial delay between retries (seconds)
            name: Scraper name for logging
        """
        self.timeout = timeout
        self.retries = retries
        self.retry_delay = retry_delay
        self.name = name
        self.session = self._create_session()
    
    def _create_session(self) -> requests.Session:
        """Create requests session with retry strategy."""
        session = requests.Session()
        
        # Retry strategy: exponential backoff
        retry_strategy = Retry(
            total=self.retries,
            backoff_factor=1,  # 1s, 2s, 4s, 8s
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS"]
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        # Set user agent
        session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })
        
        return session
    
    def fetch(self, url: str) -> str:
        """
        Fetch content from URL with retry logic.
        
        Args:
            url: URL to fetch
            
        Returns:
            Raw content as string
            
        Raises:
            Exception: If all retries fail
        """
        for attempt in range(self.retries):
            try:
                logger.debug(f"{self.name}: Fetching {url} (attempt {attempt + 1}/{self.retries})")
                
                response = self.session.get(
                    url,
                    timeout=self.timeout,
                    allow_redirects=True
                )
                response.raise_for_status()
                
                logger.debug(f"{self.name}: Successfully fetched {url}")
                return response.text
                
            except requests.exceptions.Timeout:
                logger.warning(f"{self.name}: Timeout on {url} (attempt {attempt + 1})")
                if attempt < self.retries - 1:
                    time.sleep(self.retry_delay * (2 ** attempt))
                    
            except requests.exceptions.ConnectionError as e:
                logger.warning(f"{self.name}: Connection error on {url}: {e}")
                if attempt < self.retries - 1:
                    time.sleep(self.retry_delay * (2 ** attempt))
                    
            except requests.exceptions.HTTPError as e:
                logger.error(f"{self.name}: HTTP error {e.response.status_code} on {url}")
                if e.response.status_code in [404, 403]:
                    raise  # Don't retry on 404/403
                if attempt < self.retries - 1:
                    time.sleep(self.retry_delay * (2 ** attempt))
                    
            except Exception as e:
                logger.error(f"{self.name}: Unexpected error fetching {url}: {e}")
                if attempt < self.retries - 1:
                    time.sleep(self.retry_delay * (2 ** attempt))
        
        raise Exception(f"Failed to fetch {url} after {self.retries} attempts")
    
    def validate_record(self, record: Dict) -> bool:
        """
        Validate extracted record has required fields.
        Override in subclass for custom validation.
        
        Args:
            record: Data record to validate
            
        Returns:
            True if valid, False otherwise
        """
        required_fields = ["title", "url", "date"]
        return all(field in record for field in required_fields)
    
    @abstractmethod
    def parse_content(self, content: str) -> List[Dict]:
        """
        Parse content and extract data. Must be implemented by subclass.
        
        Args:
            content: Raw HTML/content to parse
            
        Returns:
            List of extracted data records
        """
        pass
    
    def run(self, url: str) -> List[Dict]:
        """
        Full scrape pipeline: fetch → parse → validate.
        
        Args:
            url: URL to scrape
            
        Returns:
            List of validated records
        """
        try:
            logger.info(f"{self.name}: Starting scrape of {url}")
            
            # Fetch content
            content = self.fetch(url)
            
            # Parse content
            records = self.parse_content(content)
            logger.info(f"{self.name}: Parsed {len(records)} records")
            
            # Validate records
            valid_records = [
                r for r in records
                if self.validate_record(r)
            ]
            logger.info(f"{self.name}: {len(valid_records)} valid records")
            
            return valid_records
            
        except Exception as e:
            logger.error(f"{self.name}: Error scraping {url}: {e}")
            return []
    
    def close(self):
        """Clean up resources."""
        if self.session:
            self.session.close()
