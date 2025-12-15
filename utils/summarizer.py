 
"""
utils/summarizer.py - Enhanced RFP Summarizer
Combines text processing with AI-powered insights
"""

from typing import Dict, List
import logging
from datetime import datetime
from tools.text_processor import TextProcessor

logger = logging.getLogger(__name__)


class EnhancedSummarizer:
    """
    Enhanced RFP summarizer that combines rule-based and AI analysis.
    """
    
    def __init__(self):
        self.text_processor = TextProcessor()
    
    def enhance_rfp(self, rfp: Dict) -> Dict:
        """
        Enhance RFP data with analysis and insights.
        Returns enhanced RFP dictionary.
        """
        try:
            enhanced = rfp.copy()
            
            # 1. Calculate relevance score
            relevance_score = self.text_processor.calculate_relevance_score(rfp)
            enhanced['relevance_score'] = relevance_score
            
            # 2. Extract requirements
            requirements = self.text_processor.extract_requirements(rfp)
            enhanced['key_requirements'] = requirements
            
            # 3. Categorize
            category = self.text_processor.categorize_rfp(rfp)
            enhanced['category'] = category
            
            # 4. Generate smart summary
            smart_summary = self.text_processor.generate_summary(rfp)
            enhanced['smart_summary'] = smart_summary
            
            # 5. Deadline analysis
            deadline_info = self.text_processor.extract_deadline_info(
                rfp.get('deadline', '')
            )
            enhanced['deadline_info'] = deadline_info
            
            # 6. Determine priority
            priority = self.text_processor.determine_priority(
                relevance_score,
                rfp.get('estimated_value', ''),
                rfp.get('deadline', '')
            )
            enhanced['priority'] = priority
            
            # 7. Add metadata
            enhanced['analyzed_at'] = datetime.now().isoformat()
            enhanced['analysis_version'] = '1.0'
            
            # 8. Generate insights
            insights = self._generate_insights(enhanced)
            enhanced['insights'] = insights
            
            logger.debug(f"Enhanced RFP: {rfp.get('title', 'Unknown')[:50]}... (Score: {relevance_score})")
            
            return enhanced
            
        except Exception as e:
            logger.error(f"Error enhancing RFP: {e}")
            rfp['enhancement_error'] = str(e)
            return rfp
    
    def enhance_batch(self, rfps: List[Dict]) -> List[Dict]:
        """
        Enhance a batch of RFPs.
        Returns list of enhanced RFPs sorted by relevance.
        """
        logger.info(f"Enhancing {len(rfps)} RFPs...")
        
        enhanced_rfps = []
        for i, rfp in enumerate(rfps):
            enhanced = self.enhance_rfp(rfp)
            enhanced_rfps.append(enhanced)
            
            if (i + 1) % 5 == 0:
                logger.info(f"  → Processed {i + 1}/{len(rfps)} RFPs")
        
        # Sort by relevance score
        enhanced_rfps.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
        
        logger.info(f"✅ Enhanced {len(enhanced_rfps)} RFPs")
        return enhanced_rfps
    
    def _generate_insights(self, rfp: Dict) -> Dict:
        """
        Generate actionable insights from enhanced RFP.
        """
        insights = {
            'recommendation': '',
            'strengths': [],
            'concerns': [],
            'action_items': []
        }
        
        score = rfp.get('relevance_score', 0)
        priority = rfp.get('priority', 'LOW')
        
        # Recommendation
        if score >= 75:
            insights['recommendation'] = 'PURSUE - High alignment with capabilities'
        elif score >= 50:
            insights['recommendation'] = 'REVIEW - Moderate opportunity'
        else:
            insights['recommendation'] = 'MONITOR - Low priority'
        
        # Strengths
        if rfp.get('key_requirements'):
            insights['strengths'].append('Clear technical requirements specified')
        
        if rfp.get('estimated_value'):
            insights['strengths'].append('Project value disclosed')
        
        if rfp.get('source_type') in ['development_bank', 'government']:
            insights['strengths'].append('Credible procurement source')
        
        # Concerns
        deadline_info = rfp.get('deadline_info', {})
        if deadline_info.get('urgency') == 'URGENT':
            insights['concerns'].append('Tight deadline - immediate action required')
        elif deadline_info.get('urgency') == 'EXPIRED':
            insights['concerns'].append('Deadline expired - monitor for extensions')
        
        if not rfp.get('estimated_value'):
            insights['concerns'].append('Project value not disclosed')
        
        # Action items
        if priority == 'HIGH':
            insights['action_items'] = [
                'Technical team review specifications',
                'Pricing team prepare cost estimate',
                'Begin proposal preparation'
            ]
        elif priority == 'MEDIUM':
            insights['action_items'] = [
                'Schedule technical feasibility review',
                'Request additional information if available'
            ]
        else:
            insights['action_items'] = [
                'Add to monitoring list',
                'Review for future similar opportunities'
            ]
        
        return insights
    
    def generate_executive_summary(self, rfps: List[Dict]) -> Dict:
        """
        Generate executive summary of all RFPs.
        """
        if not rfps:
            return {'error': 'No RFPs to summarize'}
        
        # Calculate statistics
        total = len(rfps)
        high_priority = len([r for r in rfps if r.get('priority') == 'HIGH'])
        medium_priority = len([r for r in rfps if r.get('priority') == 'MEDIUM'])
        low_priority = len([r for r in rfps if r.get('priority') == 'LOW'])
        
        avg_score = sum(r.get('relevance_score', 0) for r in rfps) / total
        
        # Category distribution
        categories = {}
        for rfp in rfps:
            cat = rfp.get('category', 'unknown')
            categories[cat] = categories.get(cat, 0) + 1
        
        # Source distribution
        sources = {}
        for rfp in rfps:
            source = rfp.get('source', 'Unknown')
            sources[source] = sources.get(source, 0) + 1
        
        # Top opportunities
        top_rfps = rfps[:5]  # Assuming sorted by relevance
        
        summary = {
            'overview': {
                'total_rfps': total,
                'high_priority': high_priority,
                'medium_priority': medium_priority,
                'low_priority': low_priority,
                'average_relevance': round(avg_score, 1)
            },
            'distribution': {
                'by_category': categories,
                'by_source': sources
            },
            'top_opportunities': [
                {
                    'title': rfp.get('title', 'Unknown')[:70],
                    'score': rfp.get('relevance_score', 0),
                    'priority': rfp.get('priority', 'LOW'),
                    'deadline': rfp.get('deadline_info', {}).get('days_remaining', 'N/A')
                }
                for rfp in top_rfps
            ],
            'recommendations': self._generate_recommendations(high_priority, medium_priority, avg_score),
            'generated_at': datetime.now().isoformat()
        }
        
        return summary
    
    def _generate_recommendations(self, high: int, medium: int, avg_score: float) -> List[str]:
        """Generate executive recommendations."""
        recommendations = []
        
        if high >= 3:
            recommendations.append(
                f"IMMEDIATE ACTION: {high} high-priority opportunities require urgent attention"
            )
        elif high >= 1:
            recommendations.append(
                f"Focus resources on {high} high-priority opportunity"
            )
        
        if medium >= 5:
            recommendations.append(
                f"Schedule reviews for {medium} medium-priority opportunities"
            )
        
        if avg_score >= 70:
            recommendations.append(
                "Strong alignment with current capabilities - expand search"
            )
        elif avg_score < 50:
            recommendations.append(
                "Low alignment detected - refine search criteria or expand capabilities"
            )
        
        recommendations.append(
            "Continue monitoring for new opportunities matching criteria"
        )
        
        return recommendations


# Test function
if __name__ == "__main__":
    summarizer = EnhancedSummarizer()
    
    test_rfp = {
        'title': 'Supply of 132kV XLPE Underground Power Cables',
        'summary': 'Procurement of high voltage cables for transmission network.',
        'source': 'World Bank',
        'source_type': 'development_bank',
        'estimated_value': 'USD 2,500,000',
        'deadline': '2025-04-15',
        'country': 'India'
    }
    
    print("Testing Enhanced Summarizer...")
    enhanced = summarizer.enhance_rfp(test_rfp)
    
    print(f"\nRelevance Score: {enhanced['relevance_score']}")
    print(f"Priority: {enhanced['priority']}")
    print(f"Category: {enhanced['category']}")
    print(f"Insights: {enhanced['insights']['recommendation']}")