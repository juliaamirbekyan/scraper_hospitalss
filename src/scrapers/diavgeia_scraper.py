"""
DIAVGEIA Scraper
Artion Medical - Tender Intelligence System

Integrates with DIAVGEIA API for Greek public procurement data.
"""

import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import requests

logger = logging.getLogger(__name__)


class DIAVGEIAIntegration:
    """Integration with DIAVGEIA public procurement API."""
    
    BASE_URL = "https://diavgeia.gov.gr/api/decisions"
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize DIAVGEIA integration.
        
        Args:
            api_key: DIAVGEIA API key (if required)
        """
        self.api_key = api_key
        self.timeout = 30
    
    def fetch_decisions(
        self,
        decision_type: str = "award",
        days_back: int = 7,
        limit: int = 1000
    ) -> List[Dict]:
        """
        Fetch decisions from DIAVGEIA API.
        
        Args:
            decision_type: Type of decision (award, tender, etc.)
            days_back: Look back N days
            limit: Maximum records to fetch
            
        Returns:
            List of decision records
        """
        records = []
        
        try:
            # Calculate date range
            from_date = (datetime.now() - timedelta(days=days_back)).date().isoformat()
            to_date = datetime.now().date().isoformat()
            
            # Build query parameters
            params = {
                'decisionType': decision_type,
                'fromDate': from_date,
                'toDate': to_date,
                'limit': limit,
                'format': 'json'
            }
            
            if self.api_key:
                params['apikey'] = self.api_key
            
            logger.info(f"Fetching DIAVGEIA {decision_type} decisions from {from_date} to {to_date}")
            
            response = requests.get(
                self.BASE_URL,
                params=params,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            data = response.json()
            
            # Extract decisions
            decisions = data.get('decisions', [])
            
            for decision in decisions:
                try:
                    record = self._parse_decision(decision)
                    if record:
                        records.append(record)
                except Exception as e:
                    logger.debug(f"Error parsing DIAVGEIA decision: {e}")
                    continue
            
            logger.info(f"DIAVGEIA: Fetched {len(records)} decisions")
            
        except Exception as e:
            logger.error(f"Error fetching DIAVGEIA data: {e}")
        
        return records
    
    @staticmethod
    def _parse_decision(decision: Dict) -> Optional[Dict]:
        """Parse DIAVGEIA decision record."""
        try:
            # Extract decision ID and metadata
            decision_id = decision.get('id')
            decision_number = decision.get('decisionNumber')
            decision_date = decision.get('decisionDate')
            decision_type = decision.get('decisionType')
            
            # Extract organization/authority
            authority = decision.get('organizationLabel', '')
            
            # Extract decision subject (tender/contract description)
            subject = decision.get('subject', '')
            
            # Extract financial data
            ada_value = decision.get('adaProjectValue')
            
            record = {
                'id': f"DIAVGEIA-{decision_id}",
                'decision_id': decision_id,
                'decision_number': decision_number,
                'decision_date': decision_date,
                'decision_type': decision_type,
                'authority': authority,
                'subject': subject,
                'value': ada_value,
                'source': 'ΔΙΑΥΓΕΙΑ (Greek Public Procurement)',
                'raw_data': decision  # Store original data
            }
            
            return record
            
        except Exception as e:
            logger.debug(f"Error in _parse_decision: {e}")
            return None
    
    def extract_contract_awards(self, decisions: List[Dict]) -> List[Dict]:
        """
        Extract contract awards from decisions.
        
        Args:
            decisions: Raw DIAVGEIA decisions
            
        Returns:
            Extracted contract award records
        """
        awards = []
        
        for decision in decisions:
            try:
                if decision.get('decision_type') != 'award':
                    continue
                
                # Extract supplier information from decision text
                subject = decision.get('subject', '')
                value = decision.get('value')
                authority = decision.get('authority', '')
                
                award_record = {
                    'id': decision.get('id'),
                    'source_id': 'DIAVGEIA',
                    'authority': authority,
                    'award_date': decision.get('decision_date'),
                    'description': subject,
                    'estimated_value': value,
                    'supplier_name': None,  # May not be available in API
                    'supplier_vat': None  # May need scraping or additional lookup
                }
                
                awards.append(award_record)
                
            except Exception as e:
                logger.debug(f"Error extracting award: {e}")
                continue
        
        logger.info(f"Extracted {len(awards)} contract awards from DIAVGEIA")
        return awards


class DIAVGEIAScraper:
    """Alternative scraper if API is not available."""
    
    def __init__(self):
        self.base_url = "https://diavgeia.gov.gr"
        self.timeout = 30
    
    def scrape_decisions(self, search_query: str = "medical") -> List[Dict]:
        """
        Scrape decisions from DIAVGEIA website.
        
        Args:
            search_query: Search term
            
        Returns:
            List of decision records
        """
        try:
            # URL for searching decisions
            search_url = f"{self.base_url}/search?query={search_query}&format=json"
            
            response = requests.get(search_url, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            decisions = data.get('results', [])
            
            logger.info(f"DIAVGEIA: Found {len(decisions)} decisions")
            
            return decisions
            
        except Exception as e:
            logger.error(f"Error scraping DIAVGEIA: {e}")
            return []
