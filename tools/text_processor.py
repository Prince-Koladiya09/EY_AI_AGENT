 
"""
tools/text_processor.py - Text Analysis and Processing Tool
Analyzes RFP text for relevance, requirements, and categorization
"""

import re
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import logging
from config import CABLE_KEYWORDS, DAYS_AHEAD

logger = logging.getLogger(__name__)


class TextProcessor:
    """
    Processes RFP text to extract insights, requirements, and relevance scores.
    """
    
    def __init__(self):
        self.cable_keywords = CABLE_KEYWORDS
        self.voltage_pattern = r'(\d+(?:\.\d+)?)\s*(?:kV|KV|kv)'
        self.length_pattern = r'(\d+(?:,\d+)*)\s*(?:km|kilometer|miles?)'
        self.currency_pattern = r'(?:USD|EUR|GBP|₹|Rs\.?)\s*(\d+(?:,\d+)*(?:\.\d+)?)'
        self.standard_pattern = r'(?:IEC|iec|IS|is|ASTM|astm)\s*(\d+)'
        
    def calculate_relevance_score(self, rfp: Dict) -> int:
        """
        Calculate relevance score for an RFP (0-100).
        Higher score = more relevant to cables/wires business.
        """
        score = 0
        
        # Combine all text fields
        text = self._combine_text_fields(rfp).lower()
        
        # 1. Keyword matching (max 40 points)
        keyword_scores = {
            'high_priority': ['132kv', '220kv', 'xlpe', 'underground cable', 'power cable'],
            'medium_priority': ['electrical', 'transmission', 'distribution', 'grid'],
            'low_priority': ['cable', 'wire', 'conductor', 'insulation']
        }
        
        for kw in keyword_scores['high_priority']:
            if kw in text:
                score += 8
        
        for kw in keyword_scores['medium_priority']:
            if kw in text:
                score += 5
        
        for kw in keyword_scores['low_priority']:
            if kw in text:
                score += 3
        
        # 2. Technical specifications present (max 25 points)
        if re.search(self.voltage_pattern, text):
            score += 10
        if re.search(self.length_pattern, text):
            score += 8
        if re.search(self.standard_pattern, text):
            score += 7
        
        # 3. Value indicators (max 15 points)
        if rfp.get('estimated_value'):
            score += 10
        if re.search(self.currency_pattern, text):
            score += 5
        
        # 4. Source credibility (max 10 points)
        credible_sources = ['world bank', 'government', 'usaspending', 'eu', 'adb']
        source = rfp.get('source', '').lower()
        if any(cs in source for cs in credible_sources):
            score += 10
        
        # 5. Deadline timing (max 10 points)
        deadline_score = self._score_deadline(rfp.get('deadline', ''))
        score += deadline_score
        
        return min(100, score)
    
    def extract_requirements(self, rfp: Dict) -> List[Dict]:
        """
        Extract technical requirements from RFP text.
        Returns list of requirement dictionaries.
        """
        text = self._combine_text_fields(rfp)
        requirements = []
        
        # Voltage requirements
        voltage_matches = re.findall(self.voltage_pattern, text, re.IGNORECASE)
        for voltage in voltage_matches:
            requirements.append({
                'type': 'voltage',
                'value': f"{voltage} kV",
                'priority': 'HIGH'
            })
        
        # Length requirements
        length_matches = re.findall(self.length_pattern, text, re.IGNORECASE)
        for length in length_matches:
            requirements.append({
                'type': 'length',
                'value': f"{length} km",
                'priority': 'MEDIUM'
            })
        
        # Standards
        standard_matches = re.findall(self.standard_pattern, text, re.IGNORECASE)
        for standard in standard_matches:
            requirements.append({
                'type': 'standard',
                'value': f"IEC {standard}",
                'priority': 'MEDIUM'
            })
        
        # Material type
        materials = ['copper', 'aluminum', 'aluminium', 'xlpe', 'pvc']
        for material in materials:
            if material in text.lower():
                requirements.append({
                    'type': 'material',
                    'value': material.upper(),
                    'priority': 'HIGH'
                })
                break
        
        return requirements[:5]  # Return top 5 requirements
    
    def categorize_rfp(self, rfp: Dict) -> str:
        """
        Categorize RFP into product type.
        Returns category string.
        """
        text = self._combine_text_fields(rfp).lower()
        
        categories = {
            'high_voltage_power': ['132kv', '220kv', '400kv', 'extra high voltage', 'ehv'],
            'medium_voltage_power': ['11kv', '33kv', '66kv', 'medium voltage'],
            'low_voltage_building': ['building wire', 'house wire', 'low voltage', 'lv'],
            'fiber_optic': ['fiber optic', 'fibre optic', 'optical fiber'],
            'coaxial': ['coaxial', 'coax cable', 'rf cable'],
            'control_cables': ['control cable', 'instrumentation', 'signal'],
            'submarine_cables': ['submarine', 'underwater', 'subsea']
        }
        
        for category, keywords in categories.items():
            if any(kw in text for kw in keywords):
                return category
        
        return 'general_cable'
    
    def determine_priority(self, relevance_score: int, 
                          estimated_value: str, 
                          deadline: str) -> str:
        """
        Determine priority level: HIGH, MEDIUM, or LOW.
        """
        priority_score = 0
        
        # Relevance contribution (0-50 points)
        priority_score += min(50, relevance_score // 2)
        
        # Value contribution (0-30 points)
        if estimated_value:
            try:
                value_num = float(re.sub(r'[^\d.]', '', estimated_value))
                if value_num > 1000000:
                    priority_score += 30
                elif value_num > 500000:
                    priority_score += 20
                elif value_num > 100000:
                    priority_score += 10
            except:
                pass
        
        # Deadline contribution (0-20 points)
        days_until = self._days_until_deadline(deadline)
        if days_until:
            if 30 < days_until <= 60:
                priority_score += 20  # Sweet spot
            elif 15 < days_until <= 30:
                priority_score += 15
            elif days_until <= 15:
                priority_score += 10  # Might be too urgent
        
        # Determine priority
        if priority_score >= 70:
            return 'HIGH'
        elif priority_score >= 40:
            return 'MEDIUM'
        else:
            return 'LOW'
    
    def generate_summary(self, rfp: Dict, max_length: int = 300) -> str:
        """
        Generate a concise, intelligent summary of the RFP.
        """
        original_summary = rfp.get('summary', '')
        
        if not original_summary:
            return f"RFP for {rfp.get('title', 'cable project')}"
        
        # If already short enough, return as is
        if len(original_summary) <= max_length:
            return original_summary
        
        # Extract key sentences
        sentences = re.split(r'[.!?]\s+', original_summary)
        
        # Prioritize sentences with keywords
        scored_sentences = []
        for sentence in sentences[:5]:  # Check first 5 sentences
            score = sum(1 for kw in self.cable_keywords if kw in sentence.lower())
            scored_sentences.append((score, sentence))
        
        # Sort by score and take best
        scored_sentences.sort(reverse=True, key=lambda x: x[0])
        
        summary = '. '.join(s[1] for s in scored_sentences[:2])
        
        if len(summary) > max_length:
            summary = summary[:max_length - 3] + "..."
        
        return summary
    
    def extract_deadline_info(self, deadline_str: str) -> Dict:
        """
        Parse deadline string and return structured info.
        """
        if not deadline_str:
            return {
                'deadline': None,
                'days_remaining': None,
                'is_valid': False,
                'urgency': 'UNKNOWN'
            }
        
        try:
            # Try parsing common date formats
            for fmt in ['%Y-%m-%d', '%Y/%m/%d', '%d-%m-%Y', '%d/%m/%Y']:
                try:
                    deadline_date = datetime.strptime(deadline_str[:10], fmt)
                    days_remaining = (deadline_date - datetime.now()).days
                    
                    # Determine urgency
                    if days_remaining < 0:
                        urgency = 'EXPIRED'
                    elif days_remaining <= 15:
                        urgency = 'URGENT'
                    elif days_remaining <= 45:
                        urgency = 'MODERATE'
                    else:
                        urgency = 'RELAXED'
                    
                    return {
                        'deadline': deadline_date.isoformat(),
                        'days_remaining': days_remaining,
                        'is_valid': 0 < days_remaining <= DAYS_AHEAD,
                        'urgency': urgency
                    }
                except ValueError:
                    continue
        except:
            pass
        
        return {
            'deadline': deadline_str,
            'days_remaining': None,
            'is_valid': False,
            'urgency': 'UNKNOWN'
        }
    
    def _combine_text_fields(self, rfp: Dict) -> str:
        """Combine all relevant text fields."""
        fields = ['title', 'summary', 'project_description']
        return ' '.join(str(rfp.get(field, '')) for field in fields)
    
    def _days_until_deadline(self, deadline_str: str) -> int:
        """Calculate days until deadline."""
        deadline_info = self.extract_deadline_info(deadline_str)
        return deadline_info.get('days_remaining', 0) or 0
    
    def _score_deadline(self, deadline_str: str) -> int:
        """Score deadline appropriateness (0-10 points)."""
        days_remaining = self._days_until_deadline(deadline_str)
        
        if not days_remaining:
            return 0
        
        if days_remaining < 0:  # Expired
            return 0
        elif days_remaining < 15:  # Too urgent
            return 3
        elif 15 <= days_remaining <= 60:  # Sweet spot
            return 10
        elif 60 < days_remaining <= 90:  # Still good
            return 7
        else:  # Too far out
            return 4


# Test function
if __name__ == "__main__":
    processor = TextProcessor()
    
    # Test RFP
    test_rfp = {
        'title': 'Supply of 132kV XLPE Underground Cables',
        'summary': 'Procurement of high voltage underground power cables for transmission network. Specifications: 132kV, XLPE insulated, copper conductor, length 50km. Must comply with IEC 60840.',
        'source': 'World Bank',
        'estimated_value': 'USD 2,500,000',
        'deadline': '2025-04-15'
    }
    
    print("Testing Text Processor...")
    print(f"\nRelevance Score: {processor.calculate_relevance_score(test_rfp)}")
    print(f"Category: {processor.categorize_rfp(test_rfp)}")
    print(f"Requirements: {processor.extract_requirements(test_rfp)}")
    print(f"Priority: {processor.determine_priority(85, test_rfp['estimated_value'], test_rfp['deadline'])}")
    print(f"Summary: {processor.generate_summary(test_rfp)}")