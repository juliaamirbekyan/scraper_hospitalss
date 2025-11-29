"""
Hospital Scraper
Artion Medical - Tender Intelligence System

Scrapes 50+ hospital procurement websites with concurrent processing.
"""

import logging
from datetime import datetime
from typing import List, Dict
from concurrent.futures import ThreadPoolExecutor, as_completed
from bs4 import BeautifulSoup
import yaml
from .base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class HospitalScraper(BaseScraper):
    """Scraper for individual hospital procurement pages."""
    
    def __init__(self, hospital_id: int, hospital_name: str):
        super().__init__(name=f"Hospital {hospital_name}")
        self.hospital_id = hospital_id
        self.hospital_name = hospital_name
    
    def parse_content(self, content: str) -> List[Dict]:
        """Parse hospital procurement HTML."""
        records = []
        
        try:
            soup = BeautifulSoup(content, 'html.parser')
            
            # Find tender/RFQ elements (adjust selectors for each hospital)
            tender_elements = soup.find_all('div', class_='tender') or \
                            soup.find_all('tr', class_='tender-row') or \
                            soup.find_all('li', class_='procurement')
            
            for element in tender_elements:
                try:
                    title = element.find(['h3', 'h4', 'span'], class_=['title', 'tender-title'])
                    deadline = element.find(['span', 'td'], class_=['deadline', 'due-date'])
                    amount = element.find(['span', 'td'], class_=['amount', 'budget'])
                    url = element.find('a')
                    
                    if not title or not url:
                        continue
                    
                    record = {
                        'id': f"HOSP-{self.hospital_id}-{datetime.now().strftime('%Y%m%d')}-{len(records)}",
                        'hospital_id': self.hospital_id,
                        'hospital_name': self.hospital_name,
                        'title': title.get_text(strip=True),
                        'deadline': deadline.get_text(strip=True) if deadline else None,
                        'amount': amount.get_text(strip=True) if amount else None,
                        'url': url.get('href', ''),
                        'source': f"Hospital: {self.hospital_name}",
                        'date': datetime.now().isoformat(),
                        'category': None  # Will be set by AI
                    }
                    
                    records.append(record)
                    
                except Exception as e:
                    logger.debug(f"Error parsing tender from {self.hospital_name}: {e}")
                    continue
            
            logger.info(f"{self.hospital_name}: Found {len(records)} tenders")
            
        except Exception as e:
            logger.error(f"Error parsing content from {self.hospital_name}: {e}")
        
        return records


class HospitalPortfolioScraper:
    """Orchestrator for scraping all hospitals with parallel processing."""
    
    def __init__(self, max_workers: int = 5):
        """
        Initialize portfolio scraper.
        
        Args:
            max_workers: Maximum concurrent threads
        """
        self.max_workers = max_workers
        self.hospitals = []
    
    def load_hospitals(self, config_file: str = "config/hospitals.yml"):
        """Load hospital configuration."""
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
                self.hospitals = config.get('hospitals', [])
                logger.info(f"Loaded {len(self.hospitals)} hospitals from config")
        except Exception as e:
            logger.error(f"Error loading hospital config: {e}")
    
    def scrape_hospital(self, hospital: Dict) -> List[Dict]:
        """Scrape single hospital."""
        try:
            hospital_id = hospital.get('id')
            hospital_name = hospital.get('english_name', hospital.get('name'))
            procurement_url = hospital.get('procurement_url')
            
            if not procurement_url:
                logger.warning(f"No procurement URL for {hospital_name}")
                return []
            
            scraper = HospitalScraper(hospital_id, hospital_name)
            tenders = scraper.run(procurement_url)
            scraper.close()
            
            return tenders
            
        except Exception as e:
            logger.error(f"Error scraping hospital {hospital.get('name')}: {e}")
            return []
    
    def scrape_all_parallel(self) -> List[Dict]:
        """Scrape all hospitals with concurrent processing."""
        all_tenders = []
        
        logger.info(f"Starting parallel scraping of {len(self.hospitals)} hospitals")
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            futures = {
                executor.submit(self.scrape_hospital, hospital): hospital
                for hospital in self.hospitals
            }
            
            # Process completed tasks
            completed = 0
            for future in as_completed(futures):
                hospital = futures[future]
                try:
                    tenders = future.result()
                    all_tenders.extend(tenders)
                    completed += 1
                    logger.info(f"Progress: {completed}/{len(self.hospitals)} hospitals")
                    
                except Exception as e:
                    logger.error(f"Error from future: {e}")
        
        logger.info(f"Hospital scraping complete: {len(all_tenders)} total tenders")
        return all_tenders
