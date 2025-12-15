"""
main.py - Main Entry Point for Sales Agent (Real Data Only)
Person 1: RFP Detection and Summarization
"""

import sys
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List

# Add project to path
sys.path.append(str(Path(__file__).parent))

from config import (
    OPENAI_API_KEY, LOG_FILE, LOG_LEVEL,
    GENERATE_CSV, GENERATE_REPORT, SYSTEM_INFO
)
from agents.sales_agent import SalesAgent
from utils.formatters import OutputFormatter

# Setup logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def print_banner():
    """Print application banner."""
    print("=" * 80)
    print("🎯 HACKATHON PROJECT - PERSON 1: SALES AGENT (REAL DATA ONLY)")
    print("=" * 80)
    print(f"Agent: {SYSTEM_INFO['agent_name']}")
    print(f"Version: {SYSTEM_INFO['version']}")
    print(f"Industry: {SYSTEM_INFO['industry']}")
    print("=" * 80)
    print()


def check_prerequisites() -> bool:
    """Check if all prerequisites are met."""
    print("🔍 Checking prerequisites...")
    
    # Check API key
    if not OPENAI_API_KEY:
        print("❌ ERROR: OPENAI_API_KEY not found in .env file")
        print("   CrewAI requires OpenAI API key to function")
        print("   Please add: OPENAI_API_KEY=your_key_here to .env")
        return False
    
    print("✅ OpenAI API key found")
    
    # Check internet connection (simple check)
    try:
        import requests
        response = requests.get("https://www.google.com", timeout=5)
        if response.status_code == 200:
            print("✅ Internet connection available")
        else:
            print("⚠️  WARNING: Internet connectivity issues detected")
    except:
        print("⚠️  WARNING: Internet connection may be unavailable")
        print("   APIs may not be reachable")
    
    # Check if output directories exist
    from config import OUTPUT_DIR, LOGS_DIR
    if not OUTPUT_DIR.exists():
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        print(f"✅ Created output directory: {OUTPUT_DIR}")
    
    if not LOGS_DIR.exists():
        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        print(f"✅ Created logs directory: {LOGS_DIR}")
    
    return True


def run_sales_agent() -> Dict:
    """
    Main execution function for Sales Agent.
    Returns results dictionary.
    """
    try:
        # Create agent
        logger.info("Initializing Sales Agent...")
        agent = SalesAgent()
        
        # Run workflow
        logger.info("Starting RFP detection and analysis workflow...")
        results = agent.run_complete_workflow()
        
        # Check if we got any RFPs
        if results['status'] == 'success':
            enhanced_rfps = results.get('enhanced_rfps', [])
            if len(enhanced_rfps) == 0:
                logger.warning("⚠️ No RFPs found from any API.")
                logger.warning("   This could mean:")
                logger.warning("   1. All 7 APIs are temporarily unavailable")
                logger.warning("   2. No cable-related RFPs found in the last 90 days")
                logger.warning("   3. API rate limits have been exceeded")
                
                # Update status to reflect no data
                results['status'] = 'no_data'
                results['message'] = 'No RFPs found from APIs'
            else:
                # Count real data
                real_count = sum(1 for r in enhanced_rfps if r.get('is_real_data', False))
                logger.info(f"✅ Found {len(enhanced_rfps)} RFPs ({real_count} real data)")
        
        return results
        
    except Exception as e:
        logger.error(f"Error in sales agent execution: {e}", exc_info=True)
        return {
            "status": "error",
            "message": str(e),
            "rfps": [],
            "metadata": {},
            "executive_summary": {},
            "for_technical_team": []
        }


def save_outputs(results: Dict) -> Dict[str, str]:
    """
    Save all output files.
    Returns dictionary of saved file paths.
    """
    formatter = OutputFormatter()
    saved_files = {}
    
    if results['status'] not in ['success', 'no_data']:
        logger.error("Cannot save outputs - workflow failed")
        return saved_files
    
    print("\n📤 Saving outputs...")
    
    # Check if we have data to save
    enhanced_rfps = results.get('enhanced_rfps', [])
    handoff_data = results.get('for_technical_team', [])
    
    if len(enhanced_rfps) == 0:
        print("⚠️  No RFPs to save - creating empty placeholder files")
        
        # Create empty placeholder files
        empty_data = {
            "metadata": {
                "fetched_at": datetime.now().isoformat(),
                "total_rfps": 0,
                "message": "No RFPs found from APIs",
                "is_real_data": False
            },
            "rfps": []
        }
        
        # Save empty files
        empty_path = formatter.save_json(empty_data, "rfps_empty.json")
        if empty_path:
            saved_files['empty_data'] = empty_path
            print(f"⚠️  Empty data saved: {empty_path}")
        
        return saved_files
    
    # 1. Primary deliverable for Person 2
    if handoff_data:
        handoff_path = formatter.save_for_technical_team(handoff_data)
        if handoff_path:
            saved_files['technical_handoff'] = handoff_path
            print(f"✅ 1. Handoff data for Technical Agent: {handoff_path}")
    
    # 2. Enhanced RFPs (complete analysis)
    enhanced_data = {
        "metadata": results.get('metadata', {}),
        "rfps": enhanced_rfps
    }
    enhanced_path = formatter.save_json(enhanced_data, "rfps_enhanced.json")
    if enhanced_path:
        saved_files['enhanced_rfps'] = enhanced_path
        print(f"✅ 2. Enhanced RFPs: {enhanced_path}")
    
    # 3. CSV export (optional)
    if GENERATE_CSV and enhanced_rfps:
        csv_path = formatter.save_csv(enhanced_rfps, "rfps_analysis.csv")
        if csv_path:
            saved_files['csv_export'] = csv_path
            print(f"✅ 3. CSV export: {csv_path}")
    
    # 4. Executive report (optional)
    if GENERATE_REPORT and results.get('executive_summary'):
        report_path = formatter.generate_report(results, "executive_report.json")
        if report_path:
            saved_files['executive_report'] = report_path
            print(f"✅ 4. Executive report: {report_path}")
        
        # Markdown version
        md_path = formatter.generate_markdown_report(results, "executive_report.md")
        if md_path:
            saved_files['markdown_report'] = md_path
            print(f"✅ 5. Markdown report: {md_path}")
    
    return saved_files


def print_summary(results: Dict):
    """Print execution summary."""
    status = results.get('status', 'unknown')
    
    print("\n" + "=" * 80)
    print("📊 EXECUTION SUMMARY")
    print("=" * 80)
    
    if status == 'error':
        print(f"\n❌ Status: ERROR")
        print(f"   Message: {results.get('message', 'Unknown error')}")
        print(f"\n➡️  NEXT STEPS:")
        print("   1. Check the error message above")
        print("   2. Check API connectivity")
        print("   3. Review logs in data/logs/agent.log")
        return
    
    metadata = results.get('metadata', {})
    executive_summary = results.get('executive_summary', {})
    enhanced_rfps = results.get('enhanced_rfps', [])
    
    if status == 'no_data' or len(enhanced_rfps) == 0:
        print(f"\n⚠️  Status: NO DATA")
        print(f"   Message: {results.get('message', 'No RFPs found from APIs')}")
        print(f"\n🔍 POSSIBLE REASONS:")
        print("   1. All APIs are temporarily unavailable")
        print("   2. No cable-related RFPs in the last 90 days")
        print("   3. API rate limits exceeded")
        print("   4. Network connectivity issues")
        print(f"\n➡️  NEXT STEPS:")
        print("   1. Check internet connection")
        print("   2. Try again in a few minutes")
        print("   3. Review API logs above")
        return
    
    # SUCCESS case - we have data
    print(f"\n✅ Status: SUCCESS")
    print(f"   Total RFPs Found: {metadata.get('total_rfps', 0)}")
    print(f"   High Priority: {metadata.get('high_priority', 0)}")
    print(f"   Medium Priority: {metadata.get('medium_priority', 0)}")
    print(f"   Low Priority: {metadata.get('low_priority', 0)}")
    
    # Real vs sample data count
    if enhanced_rfps:
        real_count = sum(1 for r in enhanced_rfps if r.get('is_real_data', False))
        if real_count > 0:
            print(f"   Real Data: {real_count} RFPs")
    
    # Top opportunity
    if enhanced_rfps:
        top_rfp = enhanced_rfps[0]
        print(f"\n🏆 TOP OPPORTUNITY:")
        print(f"   Title: {top_rfp.get('title', 'N/A')[:70]}...")
        print(f"   Relevance Score: {top_rfp.get('relevance_score', 0)}/100")
        print(f"   Priority: {top_rfp.get('priority', 'N/A')}")
        print(f"   Source: {top_rfp.get('source', 'N/A')}")
        if top_rfp.get('is_real_data', False):
            print(f"   Data Type: ✅ Real API Data")
    
    # Recommendations
    overview = executive_summary.get('overview', {})
    avg_score = overview.get('average_relevance', 0)
    
    print(f"\n💡 KEY INSIGHTS:")
    print(f"   Average Relevance Score: {avg_score}/100")
    
    if metadata.get('high_priority', 0) >= 3:
        print(f"   ⚠️  {metadata['high_priority']} HIGH-PRIORITY opportunities need immediate attention")
    
    # API sources used
    if enhanced_rfps:
        sources = list(set(r.get('source', 'Unknown') for r in enhanced_rfps))
        if sources:
            print(f"\n🌐 API SOURCES USED:")
            for source in sources[:5]:  # Show top 5
                count = sum(1 for r in enhanced_rfps if r.get('source') == source)
                print(f"   - {source}: {count} RFPs")
    
    print("\n➡️  NEXT STEPS:")
    print("   1. Review 'for_technical_agent.json' for Technical Agent (Person 2)")
    print("   2. Technical team should analyze specifications")
    print("   3. Begin SKU matching process")
    
    print("\n" + "=" * 80)


def main():
    """Main execution function."""
    print_banner()
    
    # Check prerequisites
    if not check_prerequisites():
        print("\n❌ Prerequisites not met. Exiting.")
        sys.exit(1)
    
    print("\n🚀 Starting Sales Agent workflow...")
    print("   Mode: REAL DATA ONLY (7 APIs)")
    print("=" * 80)
    
    # Run agent
    results = run_sales_agent()
    
    # Save outputs
    saved_files = save_outputs(results)
    
    if saved_files:
        print(f"\n✅ Outputs saved successfully")
        print(f"   Output directory: data/output/")
    else:
        print(f"\n⚠️  No outputs saved - no data found")
    
    # Print summary
    print_summary(results)
    
    # Exit code
    exit_code = 0
    
    if results['status'] == 'success' and len(results.get('enhanced_rfps', [])) > 0:
        print("\n✅ Sales Agent workflow completed successfully!")
        exit_code = 0
    elif results['status'] == 'no_data':
        print("\n⚠️  Sales Agent completed but found no data from APIs")
        exit_code = 2  # Special code for no data
    else:
        print("\n❌ Sales Agent workflow failed. Check logs for details.")
        exit_code = 1
    
    # Final instructions
    print("\n" + "=" * 80)
    print("📋 NEXT ACTIONS:")
    
    if exit_code == 0:
        print("1. Proceed to Person 2 (Technical Agent)")
        print("2. Use 'for_technical_agent.json' as input")
        print("3. Begin SKU matching and technical analysis")
    elif exit_code == 2:
        print("1. Check API connectivity")
        print("2. Try again later or check API status")
    else:
        print("1. Review error logs")
        print("2. Check API configurations")
        print("3. Verify internet connectivity")
    
    print("=" * 80)
    
    return exit_code


if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error in main: {e}", exc_info=True)
        print(f"\n❌ Unexpected error: {e}")
        print("Check data/logs/agent.log for details")
        sys.exit(1)