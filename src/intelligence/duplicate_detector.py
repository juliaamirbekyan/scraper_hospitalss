"""
Duplicate Detector
Artion Medical - Tender Intelligence System

Detects and removes duplicate tenders from different sources.
"""

import logging
from typing import List, Dict
from difflib import SequenceMatcher

logger = logging.getLogger(__name__)


class DuplicateDetector:
    """Detects duplicate tenders using fuzzy matching."""
    
    def __init__(
        self,
        title_threshold: float = 0.85,
        date_window_days: int = 7
    ):
        """
        Initialize duplicate detector.
        
        Args:
            title_threshold: Similarity threshold for titles (0-1)
            date_window_days: Window for date comparison
        """
        self.title_threshold = title_threshold
        self.date_window_days = date_window_days
    
    def find_duplicates(self, tenders: List[Dict]) -> List[List[Dict]]:
        """
        Find groups of duplicate tenders.
        
        Args:
            tenders: List of tender records
            
        Returns:
            List of duplicate groups (each group contains duplicates)
        """
        duplicate_groups = []
        processed = set()
        
        for i, tender1 in enumerate(tenders):
            if i in processed:
                continue
            
            duplicates = [tender1]
            
            for j, tender2 in enumerate(tenders[i+1:], start=i+1):
                if j in processed:
                    continue
                
                if self._are_duplicates(tender1, tender2):
                    duplicates.append(tender2)
                    processed.add(j)
            
            if len(duplicates) > 1:
                duplicate_groups.append(duplicates)
                processed.add(i)
        
        logger.info(f"Found {len(duplicate_groups)} duplicate groups")
        return duplicate_groups
    
    def _are_duplicates(self, tender1: Dict, tender2: Dict) -> bool:
        """
        Check if two tenders are duplicates.
        
        Args:
            tender1: First tender
            tender2: Second tender
            
        Returns:
            True if duplicates, False otherwise
        """
        # Exact ID match
        if tender1.get('id') == tender2.get('id'):
            return True
        
        # Title similarity
        title_sim = self._similarity(
            tender1.get('title', ''),
            tender2.get('title', '')
        )
        
        if title_sim < self.title_threshold:
            return False
        
        # Authority match
        authority1 = tender1.get('authority', '').lower()
        authority2 = tender2.get('authority', '').lower()
        
        if authority1 and authority2 and authority1 != authority2:
            return False
        
        # Date proximity
        try:
            from datetime import datetime, timedelta
            date1 = datetime.fromisoformat(tender1.get('date', ''))
            date2 = datetime.fromisoformat(tender2.get('date', ''))
            date_diff = abs((date1 - date2).days)
            
            if date_diff > self.date_window_days:
                return False
        except:
            pass
        
        return True
    
    @staticmethod
    def _similarity(s1: str, s2: str) -> float:
        """Calculate string similarity (0-1)."""
        if not s1 or not s2:
            return 0.0
        
        s1 = s1.lower().strip()
        s2 = s2.lower().strip()
        
        return SequenceMatcher(None, s1, s2).ratio()
    
    def remove_duplicates(self, tenders: List[Dict]) -> List[Dict]:
        """
        Remove duplicates, keeping the first occurrence.
        
        Args:
            tenders: List of tenders
            
        Returns:
            List with duplicates removed
        """
        duplicate_groups = self.find_duplicates(tenders)
        removed_ids = set()
        
        for group in duplicate_groups:
            # Keep first, mark others for removal
            for tender in group[1:]:
                removed_ids.add(id(tender))
        
        unique_tenders = [
            t for t in tenders
            if id(t) not in removed_ids
        ]
        
        removed_count = len(tenders) - len(unique_tenders)
        logger.info(f"Removed {removed_count} duplicates")
        
        return unique_tenders


class MarketShareAnalyzer:
    """Analyzes hospital-level market share."""
    
    def __init__(self):
        pass
    
    def calculate_hospital_share(
        self,
        hospital_id: int,
        contracts: List[Dict]
    ) -> Dict:
        """
        Calculate market share for a hospital.
        
        Args:
            hospital_id: Hospital ID
            contracts: List of contracts for hospital
            
        Returns:
            Market share analysis
        """
        suppliers = {}
        total_spend = 0
        
        # Group by supplier
        for contract in contracts:
            supplier_vat = contract.get('supplier_vat')
            if not supplier_vat:
                continue
            
            amount = contract.get('contract_amount', 0)
            
            if supplier_vat not in suppliers:
                suppliers[supplier_vat] = {
                    'name': contract.get('supplier_name'),
                    'vat': supplier_vat,
                    'spend': 0,
                    'contracts': 0
                }
            
            suppliers[supplier_vat]['spend'] += amount
            suppliers[supplier_vat]['contracts'] += 1
            total_spend += amount
        
        # Calculate percentages
        for vat, data in suppliers.items():
            if total_spend > 0:
                data['percentage'] = (data['spend'] / total_spend) * 100
            else:
                data['percentage'] = 0
        
        # Sort by spend
        sorted_suppliers = sorted(
            suppliers.items(),
            key=lambda x: x[1]['spend'],
            reverse=True
        )
        
        # Calculate HHI (Herfindahl-Hirschman Index)
        hhi = sum([(data['percentage'] / 100) ** 2 for _, data in sorted_suppliers]) * 10000
        
        analysis = {
            'hospital_id': hospital_id,
            'total_spend': total_spend,
            'total_suppliers': len(suppliers),
            'suppliers': [data for _, data in sorted_suppliers],
            'top_3_suppliers': [data for _, data in sorted_suppliers[:3]],
            'hhi_index': hhi,  # Market concentration
            'market_fragmented': hhi < 1500  # HHI < 1500 = fragmented
        }
        
        logger.debug(f"Hospital {hospital_id}: €{total_spend} spend, {len(suppliers)} suppliers, HHI={hhi:.0f}")
        
        return analysis
    
    def analyze_category_spend(
        self,
        hospital_id: int,
        contracts: List[Dict]
    ) -> Dict:
        """
        Analyze spend by category for a hospital.
        
        Args:
            hospital_id: Hospital ID
            contracts: List of contracts with category field
            
        Returns:
            Spend by category
        """
        categories = {}
        
        for contract in contracts:
            category = contract.get('category', 'Other')
            amount = contract.get('contract_amount', 0)
            
            if category not in categories:
                categories[category] = {
                    'spend': 0,
                    'contracts': 0
                }
            
            categories[category]['spend'] += amount
            categories[category]['contracts'] += 1
        
        # Calculate percentages
        total_spend = sum(c['spend'] for c in categories.values())
        for cat in categories.values():
            cat['percentage'] = (cat['spend'] / total_spend * 100) if total_spend > 0 else 0
        
        # Sort by spend
        sorted_categories = sorted(
            categories.items(),
            key=lambda x: x[1]['spend'],
            reverse=True
        )
        
        return {
            'hospital_id': hospital_id,
            'categories': dict(sorted_categories),
            'total_spend': total_spend
        }
