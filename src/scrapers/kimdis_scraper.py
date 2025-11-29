"""
KIMDIS Scraper
Artion Medical - Tender Intelligence System

Scrapes KIMDIS (Greek Healthcare Contracts) for contract award data.
"""

import logging
from datetime import datetime
from typing import List, Dict
from bs4 import BeautifulSoup
from .base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class KIMDISScraper(BaseScraper):
    """Scraper for KIMDIS contract data."""
    
    def __init__(self):
        super().__init__(name="KIMDIS Scraper")
        self.portal_name = "ΚΗΜΔΗΣ (Greek Healthcare Contracts)"
    
    def parse_content(self, content: str) -> List[Dict]:
        """Parse KIMDIS HTML content."""
        records = []
        
        try:
            soup = BeautifulSoup(content, 'html.parser')
            
            # Find contract elements (adapt to actual KIMDIS structure)
            contract_elements = soup.find_all('tr', class_='contract-row') or \
                               soup.find_all('div', class_='contract')
            
            for element in contract_elements:
                try:
                    # Extract contract fields
                    contract_id = element.find('td', class_='contract-id')
                    supplier_name = element.find('td', class_='supplier')
                    supplier_vat = element.find('td', class_='vat')
                    amount = element.find('td', class_='amount')
                    award_date = element.find('td', class_='award-date')
                    authority = element.find('td', class_='authority')
                    
                    if not all([contract_id, supplier_name, supplier_vat, amount]):
                        continue
                    
                    record = {
                        'id': f"KIMDIS-{contract_id.get_text(strip=True)}",
                        'supplier_name': supplier_name.get_text(strip=True),
                        'supplier_vat': supplier_vat.get_text(strip=True).replace('-', ''),
                        'contract_amount': self._parse_amount(amount.get_text(strip=True)),
                        'award_date': award_date.get_text(strip=True) if award_date else None,
                        'authority': authority.get_text(strip=True) if authority else None,
                        'source': self.portal_name,
                        'procurement_type': None,  # Will try to extract
                        'category': None  # Will be set by AI
                    }
                    
                    records.append(record)
                    
                except Exception as e:
                    logger.debug(f"Error parsing KIMDIS contract: {e}")
                    continue
            
            logger.info(f"KIMDIS: Found {len(records)} contracts")
            
        except Exception as e:
            logger.error(f"Error parsing KIMDIS content: {e}")
        
        return records
    
    @staticmethod
    def _parse_amount(amount_str: str) -> float:
        """Parse amount string to float."""
        try:
            # Remove currency symbols and commas
            amount_str = amount_str.replace('€', '').replace(',', '.').strip()
            return float(amount_str)
        except:
            return None


class KIMDISIntegration:
    """Integration with KIMDIS data source."""
    
    def __init__(self):
        self.scraper = KIMDISScraper()
    
    def fetch_contracts(self, url: str) -> List[Dict]:
        """
        Fetch contract data from KIMDIS.
        
        Args:
            url: KIMDIS URL to scrape
            
        Returns:
            List of contract records
        """
        try:
            logger.info(f"Fetching KIMDIS contracts from {url}")
            contracts = self.scraper.run(url)
            return contracts
        except Exception as e:
            logger.error(f"Error fetching KIMDIS data: {e}")
            return []
    
    def enrich_contract_data(self, contracts: List[Dict]) -> List[Dict]:
        """
        Enrich contract data with additional information.
        
        Args:
            contracts: Raw contract data
            
        Returns:
            Enriched contract data
        """
        enriched = []
        
        for contract in contracts:
            try:
                # Add calculated fields
                contract['supplier_country'] = self._extract_country_from_vat(
                    contract.get('supplier_vat', '')
                )
                contract['is_greek_supplier'] = contract['supplier_country'] == 'GR'
                contract['data_source'] = 'KIMDIS'
                contract['import_date'] = datetime.now().isoformat()
                
                enriched.append(contract)
                
            except Exception as e:
                logger.warning(f"Error enriching contract: {e}")
                continue
        
        return enriched
    
    @staticmethod
    def _extract_country_from_vat(vat: str) -> str:
        """Extract country code from VAT number."""
        # VAT format: CCXXXXXXX (first 2 chars are country code)
        if len(vat) >= 2:
            return vat[:2].upper()
        return 'UNKNOWN'
    
    def close(self):
        """Clean up resources."""
        if self.scraper:
            self.scraper.close()
