 
"""
utils/formatters.py - Output Formatting Utilities
Formats data for different outputs (JSON, CSV, reports)
"""

import json
import csv
from pathlib import Path
from typing import List, Dict
from datetime import datetime
import logging
from config import OUTPUT_DIR

logger = logging.getLogger(__name__)


class OutputFormatter:
    """
    Handles formatting and saving of RFP data in various formats.
    """
    
    def __init__(self, output_dir: Path = OUTPUT_DIR):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def save_json(self, data: Dict, filename: str) -> str:
        """Save data as JSON file."""
        filepath = self.output_dir / filename
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"💾 Saved JSON: {filepath}")
            return str(filepath)
        except Exception as e:
            logger.error(f"Error saving JSON: {e}")
            return ""
    
    def save_csv(self, rfps: List[Dict], filename: str = "rfps.csv") -> str:
        """Save RFPs as CSV file."""
        filepath = self.output_dir / filename
        
        if not rfps:
            logger.warning("No RFPs to save as CSV")
            return ""
        
        try:
            # Define CSV columns
            fieldnames = [
                'RFP_ID', 'Title', 'Source', 'Country', 'Deadline',
                'Days_Remaining', 'Priority', 'Relevance_Score',
                'Category', 'Estimated_Value', 'Link'
            ]
            
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                
                for i, rfp in enumerate(rfps):
                    deadline_info = rfp.get('deadline_info', {})
                    
                    row = {
                        'RFP_ID': f"RFP_{i+1:03d}",
                        'Title': rfp.get('title', '')[:100],
                        'Source': rfp.get('source', ''),
                        'Country': rfp.get('country', ''),
                        'Deadline': rfp.get('deadline', ''),
                        'Days_Remaining': deadline_info.get('days_remaining', 'N/A'),
                        'Priority': rfp.get('priority', 'LOW'),
                        'Relevance_Score': rfp.get('relevance_score', 0),
                        'Category': rfp.get('category', ''),
                        'Estimated_Value': rfp.get('estimated_value', ''),
                        'Link': rfp.get('link', '')
                    }
                    writer.writerow(row)
            
            logger.info(f"💾 Saved CSV: {filepath}")
            return str(filepath)
        except Exception as e:
            logger.error(f"Error saving CSV: {e}")
            return ""
    
    def generate_report(self, results: Dict, filename: str = "sales_report.json") -> str:
        """Generate comprehensive sales report."""
        filepath = self.output_dir / filename
        
        try:
            metadata = results.get('metadata', {})
            executive_summary = results.get('executive_summary', {})
            enhanced_rfps = results.get('enhanced_rfps', [])
            
            report = {
                "report_metadata": {
                    "generated_at": datetime.now().isoformat(),
                    "report_type": "Sales Agent RFP Analysis",
                    "agent_version": "1.0.0"
                },
                "executive_summary": executive_summary,
                "statistics": {
                    "total_rfps": metadata.get('total_rfps', 0),
                    "high_priority": metadata.get('high_priority', 0),
                    "medium_priority": metadata.get('medium_priority', 0),
                    "low_priority": metadata.get('low_priority', 0)
                },
                "top_opportunities": self._extract_top_opportunities(enhanced_rfps, 5),
                "source_breakdown": self._calculate_source_breakdown(enhanced_rfps),
                "category_breakdown": self._calculate_category_breakdown(enhanced_rfps),
                "recommendations": self._generate_recommendations(metadata)
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            
            logger.info(f"📊 Generated report: {filepath}")
            return str(filepath)
        except Exception as e:
            logger.error(f"Error generating report: {e}")
            return ""
    
    def save_for_technical_team(self, handoff_data: List[Dict], 
                                filename: str = "for_technical_agent.json") -> str:
        """
        Save structured data for Person 2 (Technical Agent).
        This is the primary deliverable for the next stage.
        """
        filepath = self.output_dir / filename
        
        try:
            output = {
                "metadata": {
                    "from_agent": "Sales Agent (Person 1)",
                    "to_agent": "Technical Agent (Person 2)",
                    "generated_at": datetime.now().isoformat(),
                    "total_rfps": len(handoff_data),
                    "description": "RFPs ready for SKU matching and technical analysis",
                    "next_steps": [
                        "Parse technical specifications",
                        "Match to product SKUs",
                        "Generate spec comparison table"
                    ]
                },
                "rfps": handoff_data
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(output, f, indent=2, ensure_ascii=False)
            
            logger.info(f"📤 Saved handoff data: {filepath}")
            logger.info(f"   → {len(handoff_data)} RFPs ready for Technical Agent")
            return str(filepath)
        except Exception as e:
            logger.error(f"Error saving handoff data: {e}")
            return ""
    
    def _extract_top_opportunities(self, rfps: List[Dict], count: int = 5) -> List[Dict]:
        """Extract top N opportunities."""
        top_rfps = sorted(rfps, key=lambda x: x.get('relevance_score', 0), reverse=True)[:count]
        
        return [
            {
                "rank": i + 1,
                "title": rfp.get('title', '')[:80],
                "relevance_score": rfp.get('relevance_score', 0),
                "priority": rfp.get('priority', 'LOW'),
                "estimated_value": rfp.get('estimated_value', 'Not disclosed'),
                "deadline": rfp.get('deadline', 'Not specified'),
                "source": rfp.get('source', 'Unknown')
            }
            for i, rfp in enumerate(top_rfps)
        ]
    
    def _calculate_source_breakdown(self, rfps: List[Dict]) -> Dict:
        """Calculate RFP distribution by source."""
        sources = {}
        for rfp in rfps:
            source = rfp.get('source', 'Unknown')
            sources[source] = sources.get(source, 0) + 1
        return sources
    
    def _calculate_category_breakdown(self, rfps: List[Dict]) -> Dict:
        """Calculate RFP distribution by category."""
        categories = {}
        for rfp in rfps:
            category = rfp.get('category', 'unknown')
            categories[category] = categories.get(category, 0) + 1
        return categories
    
    def _generate_recommendations(self, metadata: Dict) -> List[str]:
        """Generate actionable recommendations."""
        recommendations = []
        
        high = metadata.get('high_priority', 0)
        medium = metadata.get('medium_priority', 0)
        total = metadata.get('total_rfps', 0)
        
        if high >= 3:
            recommendations.append(
                f"URGENT: {high} high-priority RFPs require immediate technical review"
            )
        
        if medium >= 5:
            recommendations.append(
                f"Schedule technical reviews for {medium} medium-priority opportunities"
            )
        
        if total >= 10:
            recommendations.append(
                "Strong pipeline - consider expanding technical team capacity"
            )
        
        recommendations.append(
            "Continue monitoring APIs for new opportunities"
        )
        
        return recommendations
    
    def generate_markdown_report(self, results: Dict, 
                                 filename: str = "sales_report.md") -> str:
        """Generate human-readable Markdown report."""
        filepath = self.output_dir / filename
        
        try:
            metadata = results.get('metadata', {})
            executive_summary = results.get('executive_summary', {})
            enhanced_rfps = results.get('enhanced_rfps', [])
            
            # Build markdown content
            md_content = f"""# Sales Agent RFP Analysis Report

**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Agent**: Sales Agent (Person 1)

---

## Executive Summary

### Overview
- **Total RFPs Found**: {metadata.get('total_rfps', 0)}
- **High Priority**: {metadata.get('high_priority', 0)}
- **Medium Priority**: {metadata.get('medium_priority', 0)}
- **Low Priority**: {metadata.get('low_priority', 0)}

### Top 5 Opportunities

"""
            
            # Add top opportunities
            top_5 = self._extract_top_opportunities(enhanced_rfps, 5)
            for opp in top_5:
                md_content += f"""
#### {opp['rank']}. {opp['title']}
- **Score**: {opp['relevance_score']}/100
- **Priority**: {opp['priority']}
- **Value**: {opp['estimated_value']}
- **Deadline**: {opp['deadline']}
- **Source**: {opp['source']}

"""
            
            # Add recommendations
            md_content += """
---

## Recommendations

"""
            recommendations = self._generate_recommendations(metadata)
            for rec in recommendations:
                md_content += f"- {rec}\n"
            
            md_content += """
---

## Next Steps

1. **Technical Agent (Person 2)**: Parse technical specifications and match to SKUs
2. **Pricing Agent (Person 3)**: Generate cost estimates for matched SKUs
3. **Orchestrator (Person 4)**: Compile final RFP responses

---

*Report generated by Sales Agent v1.0*
"""
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(md_content)
            
            logger.info(f"📄 Generated Markdown report: {filepath}")
            return str(filepath)
        except Exception as e:
            logger.error(f"Error generating Markdown report: {e}")
            return ""


# Test
if __name__ == "__main__":
    formatter = OutputFormatter()
    
    # Test data
    test_rfps = [
        {
            'title': 'Test RFP 1',
            'source': 'World Bank',
            'country': 'India',
            'deadline': '2025-04-15',
            'deadline_info': {'days_remaining': 120},
            'priority': 'HIGH',
            'relevance_score': 85,
            'category': 'high_voltage_power',
            'estimated_value': 'USD 2,000,000',
            'link': 'https://example.com/rfp1'
        }
    ]
    
    print("Testing formatters...")
    csv_path = formatter.save_csv(test_rfps, "test.csv")
    print(f"CSV saved to: {csv_path}")