"""
Scrapers Module
Artion Medical - Tender Intelligence System

Contains all data collection scrapers:
- Tender portals (TEYD, Greek, Cyprus)
- Hospital websites
- KIMDIS integration
- DIAVGEIA integration
"""

from .base_scraper import BaseScraper
from .tender_portals import TenderPortalScraper, TEYDScraper, GreekTenderScraper, CyprusTenderScraper
from .hospital_scraper import HospitalPortfolioScraper, HospitalScraper
from .kimdis_scraper import KIMDISIntegration, KIMDISScraper
from .diavgeia_scraper import DIAVGEIAIntegration, DIAVGEIAScraper

__all__ = [
    'BaseScraper',
    'TenderPortalScraper',
    'TEYDScraper',
    'GreekTenderScraper',
    'CyprusTenderScraper',
    'HospitalPortfolioScraper',
    'HospitalScraper',
    'KIMDISIntegration',
    'KIMDISScraper',
    'DIAVGEIAIntegration',
    'DIAVGEIAScraper'
]
