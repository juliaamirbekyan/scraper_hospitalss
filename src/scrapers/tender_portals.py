"""
Tender Portal Scrapers
Artion Medical - Tender Intelligence System

Scrapes national tender portals:
- TEYD (TED/EU)
- Greek Tender Portal (epsilon.eeae.gr)
- Cyprus Tender Portal
"""

import logging
from datetime import datetime
from typing import List, Dict
from bs4 import BeautifulSoup
from .base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class TEYDScraper(BaseScraper):
    """Scraper for TEYD (TED/EU) European tenders."""
    
    def __init__(self):
        super().__init__(name="TEYD Scraper")
        self.portal_name = "TEYD (TED/EU)"
    
    def parse_content(self, content: str) -> List[Dict]:
        """Parse TED HTML content."""
        records = []
        
        try:
            soup = BeautifulSoup(content, 'html.parser')
            
            # Find tender rows (adapt selector based on actual TED HTML structure)
            tender_elements = soup.find_all('tr', class_='notice-row')
            
            for element in tender_elements:
                try:
                    # Extract fields (adjust selectors as needed)
                    title = element.find('td', class_='notice-title')
                    authority = element.find('td', class_='authority')
                    deadline = element.find('td', class_='deadline')
                    url = element.find('a')
                    
                    if not all([title, authority, deadline, url]):
                        continue
                    
                    record = {
                        'id': f"TEYD-{datetime.now().strftime('%Y%m%d')}-{len(records)}",
                        'title': title.get_text(strip=True),
                        'authority': authority.get_text(strip=True),
                        'deadline': deadline.get_text(strip=True),
                        'url': url.get('href', ''),
                        'source': self.portal_name,
                        'date': datetime.now().isoformat(),
                        'category': None,  # Will be set by AI
                        'budget': None
                    }
                    
                    records.append(record)
                    
                except Exception as e:
                    logger.warning(f"Error parsing TEYD tender: {e}")
                    continue
            
            logger.info(f"TEYD: Found {len(records)} tenders")
            
        except Exception as e:
            logger.error(f"Error parsing TEYD content: {e}")
        
        return records


class GreekTenderScraper(BaseScraper):
    """Scraper for Greek Tender Portal (epsilon.eeae.gr)."""
    
    def __init__(self):
        super().__init__(name="Greek Tender Scraper")
        self.portal_name = "Greek Tender Portal"
    
    def parse_content(self, content: str) -> List[Dict]:
        """Parse Greek tender portal HTML."""
        records = []
        
        try:
            soup = BeautifulSoup(content, 'html.parser')
            
            # Find tender elements (adapt to actual structure)
            tender_elements = soup.find_all('div', class_='tender-item')
            
            for element in tender_elements:
                try:
                    title = element.find('span', class_='title')
                    authority = element.find('span', class_='authority')
                    deadline = element.find('span', class_='deadline')
                    url = element.find('a', class_='tender-link')
                    budget = element.find('span', class_='budget')
                    
                    if not all([title, authority, deadline, url]):
                        continue
                    
                    record = {
                        'id': f"GREEK-{datetime.now().strftime('%Y%m%d')}-{len(records)}",
                        'title': title.get_text(strip=True),
                        'authority': authority.get_text(strip=True),
                        'deadline': deadline.get_text(strip=True),
                        'url': url.get('href', ''),
                        'source': self.portal_name,
                        'date': datetime.now().isoformat(),
                        'budget': budget.get_text(strip=True) if budget else None,
                        'category': None  # Will be set by AI
                    }
                    
                    records.append(record)
                    
                except Exception as e:
                    logger.warning(f"Error parsing Greek tender: {e}")
                    continue
            
            logger.info(f"Greek Portal: Found {len(records)} tenders")
            
        except Exception as e:
            logger.error(f"Error parsing Greek tender content: {e}")
        
        return records


class CyprusTenderScraper(BaseScraper):
    """Scraper for Cyprus Tender Portal."""
    
    def __init__(self):
        super().__init__(name="Cyprus Tender Scraper")
        self.portal_name = "Cyprus Tender Portal"
    
    def parse_content(self, content: str) -> List[Dict]:
        """Parse Cyprus tender portal HTML."""
        records = []
        
        try:
            soup = BeautifulSoup(content, 'html.parser')
            
            # Find tender elements (adapt to actual structure)
            tender_elements = soup.find_all('div', class_='tender')
            
            for element in tender_elements:
                try:
                    title = element.find('h3', class_='title')
                    authority = element.find('p', class_='authority')
                    deadline = element.find('p', class_='deadline')
                    url = element.find('a')
                    
                    if not all([title, authority, deadline, url]):
                        continue
                    
                    record = {
                        'id': f"CYPRUS-{datetime.now().strftime('%Y%m%d')}-{len(records)}",
                        'title': title.get_text(strip=True),
                        'authority': authority.get_text(strip=True),
                        'deadline': deadline.get_text(strip=True),
                        'url': url.get('href', ''),
                        'source': self.portal_name,
                        'date': datetime.now().isoformat(),
                        'category': None  # Will be set by AI
                    }
                    
                    records.append(record)
                    
                except Exception as e:
                    logger.warning(f"Error parsing Cyprus tender: {e}")
                    continue
            
            logger.info(f"Cyprus Portal: Found {len(records)} tenders")
            
        except Exception as e:
            logger.error(f"Error parsing Cyprus tender content: {e}")
        
        return records


class TenderPortalScraper:
    """Orchestrator for all tender portal scrapers."""
    
    def __init__(self):
        self.scrapers = {
            'teyd': TEYDScraper(),
            'greek': GreekTenderScraper(),
            'cyprus': CyprusTenderScraper()
        }
    
    def scrape_all(self, urls: Dict[str, str]) -> List[Dict]:
        """
        Scrape all tender portals.
        
        Args:
            urls: Dict with portal names as keys and URLs as values
            
        Returns:
            List of all tenders from all portals
        """
        all_tenders = []
        
        for portal_name, url in urls.items():
            if portal_name not in self.scrapers:
                logger.warning(f"No scraper for portal: {portal_name}")
                continue
            
            try:
                scraper = self.scrapers[portal_name]
                logger.info(f"Scraping {portal_name} from {url}")
                tenders = scraper.run(url)
                all_tenders.extend(tenders)
                
            except Exception as e:
                logger.error(f"Error scraping {portal_name}: {e}")
                continue
        
        logger.info(f"Total tenders scraped: {len(all_tenders)}")
        return all_tenders
    
    def close(self):
        """Clean up all scrapers."""
        for scraper in self.scrapers.values():
            scraper.close()
