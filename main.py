"""
Main Entry Point
Artion Medical - Tender Intelligence System

Run the complete scraping, analysis, and reporting pipeline.
"""

import logging
import sys
from datetime import datetime
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from automation import LoggerSetup, RetryHandler, ErrorHandler, DailyScheduler
from scrapers import (
    TenderPortalScraper,
    HospitalPortfolioScraper,
    KIMDISIntegration,
    DIAVGEIAIntegration
)
from ai import OpenAIClient, PDFProcessor
from intelligence import DuplicateDetector, MarketShareAnalyzer

# Setup logging
logger = LoggerSetup.setup(level='INFO')
logger = logging.getLogger(__name__)


def load_config():
    """Load configuration from YAML."""
    import yaml
    import os
    
    config_file = 'config/config.yml'
    
    if not os.path.exists(config_file):
        logger.warning(f"Config file not found: {config_file}")
        return {}
    
    with open(config_file, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    return config


def scrape_tenders(config: dict) -> list:
    """Scrape all tender sources."""
    logger.info("=" * 60)
    logger.info("Starting Tender Collection Phase")
    logger.info("=" * 60)
    
    all_tenders = []
    
    try:
        # Tender Portals
        if config.get('scraping', {}).get('tender_portals', {}).get('teyd', {}).get('enabled'):
            logger.info("Scraping TEYD (TED/EU)...")
            scraper = TenderPortalScraper()
            tenders = scraper.scrape_all({
                'teyd': config['scraping']['tender_portals']['teyd'].get('url', '')
            })
            all_tenders.extend(tenders)
        
        # Hospital Websites
        if config.get('scraping', {}).get('hospitals', {}).get('enabled'):
            logger.info("Scraping Hospital Procurement Sites...")
            hospital_scraper = HospitalPortfolioScraper(
                max_workers=config.get('scraping', {}).get('hospitals', {}).get('parallel_threads', 5)
            )
            hospital_scraper.load_hospitals()
            tenders = hospital_scraper.scrape_all_parallel()
            all_tenders.extend(tenders)
    
    except Exception as e:
        logger.error(f"Error during scraping: {e}")
    
    logger.info(f"Total tenders collected: {len(all_tenders)}")
    return all_tenders


def scrape_contracts(config: dict) -> list:
    """Scrape contract awards from KIMDIS and DIAVGEIA."""
    logger.info("=" * 60)
    logger.info("Starting Contract Collection Phase")
    logger.info("=" * 60)
    
    all_contracts = []
    
    try:
        # KIMDIS
        if config.get('scraping', {}).get('kimdis', {}).get('enabled'):
            logger.info("Fetching KIMDIS contracts...")
            kimdis = KIMDISIntegration()
            url = config['scraping']['kimdis'].get('scraping_url', '')
            contracts = kimdis.fetch_contracts(url)
            contracts = kimdis.enrich_contract_data(contracts)
            all_contracts.extend(contracts)
            kimdis.close()
        
        # DIAVGEIA
        if config.get('scraping', {}).get('diavgeia', {}).get('enabled'):
            logger.info("Fetching DIAVGEIA decisions...")
            diavgeia = DIAVGEIAIntegration()
            decisions = diavgeia.fetch_decisions(decision_type='award', days_back=7)
            all_contracts.extend(diavgeia.extract_contract_awards(decisions))
    
    except Exception as e:
        logger.error(f"Error fetching contracts: {e}")
    
    logger.info(f"Total contracts collected: {len(all_contracts)}")
    return all_contracts


def process_with_ai(tenders: list, config: dict) -> list:
    """Filter and classify tenders using OpenAI."""
    logger.info("=" * 60)
    logger.info("Starting AI Processing Phase")
    logger.info("=" * 60)
    
    try:
        openai_client = OpenAIClient()
        categories = config.get('ai', {}).get('categories', [])
        
        processed_tenders = []
        
        for i, tender in enumerate(tenders):
            try:
                logger.debug(f"Processing tender {i+1}/{len(tenders)}: {tender.get('title', '')[:50]}")
                
                # Classify tender
                classification = openai_client.classify_tender(
                    f"{tender.get('title', '')} {tender.get('description', '')[:500]}",
                    categories
                )
                
                # Update tender with AI classification
                tender['ai_category'] = classification.get('primary_category')
                tender['ai_confidence'] = classification.get('confidence')
                tender['ai_products'] = classification.get('key_products', [])
                
                # Only keep medical tenders
                if classification.get('confidence', 0) > 0.6:
                    processed_tenders.append(tender)
                
                if (i + 1) % 10 == 0:
                    logger.info(f"Processed {i+1}/{len(tenders)} tenders")
            
            except Exception as e:
                logger.warning(f"Error processing tender: {e}")
                continue
        
        logger.info(f"AI Processing complete: {len(processed_tenders)} medical tenders identified")
        return processed_tenders
    
    except Exception as e:
        logger.error(f"Error in AI processing: {e}")
        return tenders


def deduplicate_tenders(tenders: list) -> list:
    """Remove duplicate tenders."""
    logger.info("Deduplicating tenders...")
    
    try:
        dedup = DuplicateDetector()
        unique_tenders = dedup.remove_duplicates(tenders)
        logger.info(f"After deduplication: {len(unique_tenders)} tenders")
        return unique_tenders
    except Exception as e:
        logger.error(f"Error deduplicating: {e}")
        return tenders


def run_pipeline():
    """Run the complete pipeline."""
    logger.info("=" * 70)
    logger.info(f"ARTION MEDICAL - TENDER INTELLIGENCE PIPELINE")
    logger.info(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 70)
    
    try:
        # Load configuration
        config = load_config()
        
        # Phase 1: Collect Tenders
        tenders = scrape_tenders(config)
        
        # Phase 2: Collect Contracts
        contracts = scrape_contracts(config)
        
        # Phase 3: AI Processing
        tenders = process_with_ai(tenders, config)
        
        # Phase 4: Deduplication
        tenders = deduplicate_tenders(tenders)
        
        # Phase 5: Analysis
        logger.info("=" * 60)
        logger.info("Starting Analysis Phase")
        analyzer = MarketShareAnalyzer()
        
        logger.info("=" * 60)
        logger.info(f"PIPELINE COMPLETE")
        logger.info(f"Results:")
        logger.info(f"  - Tenders: {len(tenders)}")
        logger.info(f"  - Contracts: {len(contracts)}")
        logger.info(f"  - Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("=" * 70)
        
        return {
            'tenders': tenders,
            'contracts': contracts,
            'status': 'success'
        }
    
    except Exception as e:
        logger.error(f"Pipeline failed: {e}", exc_info=True)
        return {
            'status': 'error',
            'error': str(e)
        }


def main():
    """Main entry point."""
    import argparse
    import json
    
    parser = argparse.ArgumentParser(
        description='Artion Medical - Tender Intelligence System'
    )
    parser.add_argument(
        '--run-once',
        action='store_true',
        help='Run pipeline once and exit'
    )
    parser.add_argument(
        '--schedule',
        action='store_true',
        default=True,
        help='Run with scheduler (default)'
    )
    parser.add_argument(
        '--config',
        default='config/config.yml',
        help='Configuration file path'
    )
    
    args = parser.parse_args()
    
    if args.run_once:
        result = run_pipeline()
        print(json.dumps(result, indent=2, default=str))
        
    else:
        # Load configuration
        config = load_config()
        schedule_times = config.get('reporting', {}).get('schedule', {}).get('times', ['07:00', '12:00', '16:00'])
        timezone = config.get('reporting', {}).get('schedule', {}).get('timezone', 'Europe/Athens')
        
        # Start scheduler
        scheduler = DailyScheduler(run_times=schedule_times, timezone=timezone)
        scheduler.add_job(run_pipeline)
        
        logger.info(f"Starting scheduler with times: {schedule_times}")
        scheduler.start()


if __name__ == '__main__':
    main()
