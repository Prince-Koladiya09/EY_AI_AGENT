"""
agents/sales_agent.py - CrewAI Sales Agent Implementation
Person 1: RFP Detection and Summarization Agent
"""

from crewai import Agent, Task, Crew
from crewai_tools import tool
from typing import List, Dict
import json
import logging  
from config import AGENT_CONFIG, OPENAI_API_KEY
from tools.api_client import RealAPIClient
from utils.summarizer import EnhancedSummarizer

logger = logging.getLogger(__name__)


class SalesAgentTools:
    """Custom tools for the Sales Agent."""
    
    def __init__(self):
        self.api_client = RealAPIClient()
        self.summarizer = EnhancedSummarizer()
    
    @tool("Fetch RFPs from APIs")
    def fetch_rfps_tool(self) -> str:
        """
        Fetches RFP data from multiple public APIs including World Bank,
        USASpending.gov, and OpenTender. Returns JSON string of RFPs.
        """
        try:
            logger.info("Tool: Fetching RFPs from APIs...")
            rfps = self.api_client.fetch_all_rfps()
            
            if not rfps:
                return json.dumps({
                    "status": "no_data",
                    "message": "No RFPs found from APIs",
                    "rfps": []
                })
            
            return json.dumps({
                "status": "success",
                "count": len(rfps),
                "rfps": rfps
            })
        except Exception as e:
            logger.error(f"Error in fetch_rfps_tool: {e}")
            return json.dumps({
                "status": "error",
                "message": str(e),
                "rfps": []
            })
    
    @tool("Analyze RFP Relevance")
    def analyze_rfp_tool(self, rfp_json: str) -> str:
        """
        Analyzes an RFP for relevance to cables/wires business.
        Input should be JSON string of RFP data.
        Returns enhanced RFP with scores and insights.
        """
        try:
            rfp = json.loads(rfp_json)
            enhanced = self.summarizer.enhance_rfp(rfp)
            return json.dumps(enhanced)
        except Exception as e:
            logger.error(f"Error in analyze_rfp_tool: {e}")
            return json.dumps({"error": str(e)})
    
    @tool("Generate Executive Summary")
    def generate_summary_tool(self, rfps_json: str) -> str:
        """
        Generates executive summary from list of enhanced RFPs.
        Input should be JSON string of RFP list.
        Returns comprehensive summary with recommendations.
        """
        try:
            rfps = json.loads(rfps_json)
            summary = self.summarizer.generate_executive_summary(rfps)
            return json.dumps(summary, indent=2)
        except Exception as e:
            logger.error(f"Error in generate_summary_tool: {e}")
            return json.dumps({"error": str(e)})


class SalesAgent:
    """
    CrewAI-based Sales Agent for RFP Detection and Summarization.
    Implements Person 1's responsibilities from the hackathon task distribution.
    """
    
    def __init__(self):
        self.tools = SalesAgentTools()
        self.api_client = RealAPIClient()
        self.summarizer = EnhancedSummarizer()
        
        # Create the agent
        self.agent = self._create_agent()
        
    def _create_agent(self) -> Agent:
        """Create the Sales Agent with CrewAI."""
        config = AGENT_CONFIG['sales_agent']
        
        agent = Agent(
            role=config['role'],
            goal=config['goal'],
            backstory=config['backstory'],
            verbose=config['verbose'],
            allow_delegation=config['allow_delegation'],
            tools=[
                self.tools.fetch_rfps_tool,
                self.tools.analyze_rfp_tool,
                self.tools.generate_summary_tool
            ]
        )
        
        logger.info(f"✅ Created Sales Agent: {config['role']}")
        return agent
    
    def create_rfp_detection_task(self) -> Task:
        """
        Create task for RFP detection and collection.
        """
        task = Task(
            description="""
            Detect and collect RFPs from public procurement APIs:
            1. Scan World Bank, USASpending.gov, and OpenTender APIs
            2. Identify RFPs related to wires, cables, and electrical infrastructure
            3. Collect RFPs with deadlines within the next 3 months
            4. Extract title, deadline, source, country, and summary for each RFP
            5. Return structured list of relevant RFPs
            
            Focus on:
            - Power cables (high/medium/low voltage)
            - Fiber optic cables
            - Coaxial cables
            - Building wires
            - Transmission and distribution projects
            """,
            agent=self.agent,
            expected_output="JSON list of RFPs with titles, deadlines, sources, and summaries"
        )
        
        return task
    
    def create_rfp_analysis_task(self, rfps: List[Dict]) -> Task:
        """
        Create task for analyzing and prioritizing RFPs.
        """
        rfps_json = json.dumps(rfps)
        
        task = Task(
            description=f"""
            Analyze the following RFPs for relevance and priority:
            
            {rfps_json}
            
            For each RFP:
            1. Calculate relevance score (0-100) based on:
               - Keyword matching (cables, wires, electrical)
               - Technical specifications (voltage, length, standards)
               - Project value
               - Source credibility
            2. Extract key requirements (voltage, materials, standards)
            3. Categorize by cable type
            4. Determine priority (HIGH/MEDIUM/LOW)
            5. Generate actionable insights
            
            Return enhanced RFPs sorted by relevance score.
            """,
            agent=self.agent,
            expected_output="JSON list of enhanced RFPs with scores, priorities, and insights"
        )
        
        return task
    
    def create_summary_task(self, enhanced_rfps: List[Dict]) -> Task:
        """
        Create task for generating executive summary.
        """
        rfps_json = json.dumps(enhanced_rfps)
        
        task = Task(
            description=f"""
            Generate comprehensive executive summary from analyzed RFPs:
            
            {rfps_json}
            
            Include:
            1. Overview statistics (total RFPs, priority distribution, average scores)
            2. Distribution by category and source
            3. Top 5 opportunities with key details
            4. Executive recommendations
            5. Suggested next steps
            
            Format as structured JSON for easy consumption by technical team.
            """,
            agent=self.agent,
            expected_output="Executive summary with statistics, top opportunities, and recommendations"
        )
        
        return task
    
    def run_complete_workflow(self) -> Dict:
        """
        Execute the complete RFP detection and analysis workflow.
        Returns comprehensive results for handoff to Person 2.
        """
        logger.info("=" * 70)
        logger.info("🚀 STARTING SALES AGENT WORKFLOW")
        logger.info("=" * 70)
        
        try:
            # Step 1: Fetch RFPs
            logger.info("\n📡 STEP 1: Fetching RFPs from APIs...")
            rfps = self.api_client.fetch_all_rfps()
            
            if not rfps:
                logger.error("No RFPs fetched from APIs")
                return {
                    "status": "error",
                    "message": "No RFPs found",
                    "rfps": []
                }
            
            logger.info(f"✅ Fetched {len(rfps)} RFPs")
            
            # Step 2: Enhance RFPs
            logger.info("\n🧠 STEP 2: Analyzing and enhancing RFPs...")
            enhanced_rfps = self.summarizer.enhance_batch(rfps)
            logger.info(f"✅ Enhanced {len(enhanced_rfps)} RFPs")
            
            # Step 3: Generate insights
            logger.info("\n📊 STEP 3: Generating executive summary...")
            executive_summary = self.summarizer.generate_executive_summary(enhanced_rfps)
            logger.info("✅ Executive summary generated")
            
            # Prepare results
            results = {
                "status": "success",
                "metadata": {
                    "agent": "Sales Agent (Person 1)",
                    "total_rfps": len(enhanced_rfps),
                    "high_priority": len([r for r in enhanced_rfps if r.get('priority') == 'HIGH']),
                    "medium_priority": len([r for r in enhanced_rfps if r.get('priority') == 'MEDIUM']),
                    "low_priority": len([r for r in enhanced_rfps if r.get('priority') == 'LOW'])
                },
                "executive_summary": executive_summary,
                "enhanced_rfps": enhanced_rfps,
                "for_technical_team": self._prepare_handoff(enhanced_rfps)
            }
            
            logger.info("\n" + "=" * 70)
            logger.info("✅ SALES AGENT WORKFLOW COMPLETE")
            logger.info("=" * 70)
            
            return results
            
        except Exception as e:
            logger.error(f"Error in workflow: {e}")
            return {
                "status": "error",
                "message": str(e),
                "rfps": []
            }
    
    def _prepare_handoff(self, enhanced_rfps: List[Dict]) -> List[Dict]:
        """
        Prepare structured output for Person 2 (Technical Agent).
        """
        handoff_data = []
        
        for i, rfp in enumerate(enhanced_rfps):
            entry = {
                "rfp_id": f"RFP_{i+1:03d}",
                "title": rfp.get('title', ''),
                "deadline": rfp.get('deadline', ''),
                "deadline_info": rfp.get('deadline_info', {}),
                "source": rfp.get('source', ''),
                "country": rfp.get('country', ''),
                "summary": rfp.get('smart_summary', rfp.get('summary', '')),
                "link": rfp.get('link', ''),
                "relevance_score": rfp.get('relevance_score', 0),
                "priority": rfp.get('priority', 'LOW'),
                "category": rfp.get('category', ''),
                "key_requirements": rfp.get('key_requirements', []),
                "estimated_value": rfp.get('estimated_value', ''),
                "insights": rfp.get('insights', {}),
                "is_real_data": rfp.get('is_real_data', False)
            }
            handoff_data.append(entry)
        
        return handoff_data
    
    def run_with_crew(self) -> str:
        """
        Run the agent using CrewAI's Crew orchestration.
        This demonstrates the multi-agent pattern even with single agent.
        """
        # Fetch RFPs first
        rfps = self.api_client.fetch_all_rfps()
        
        if not rfps:
            return "No RFPs found from APIs"
        
        # Create tasks
        detection_task = self.create_rfp_detection_task()
        analysis_task = self.create_rfp_analysis_task(rfps)
        
        # Create crew
        crew = Crew(
            agents=[self.agent],
            tasks=[detection_task, analysis_task],
            verbose=True
        )
        
        # Execute
        result = crew.kickoff()
        
        return result


# Standalone test
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    print("Testing Sales Agent...")
    
    # Check API key
    if not OPENAI_API_KEY:
        print("❌ ERROR: OPENAI_API_KEY not set")
        print("   Please add to .env file")
        exit(1)
    
    # Create and run agent
    agent = SalesAgent()
    results = agent.run_complete_workflow()
    
    if results['status'] == 'success':
        print(f"\n✅ Success! Found {results['metadata']['total_rfps']} RFPs")
        print(f"   High Priority: {results['metadata']['high_priority']}")
        print(f"   Medium Priority: {results['metadata']['medium_priority']}")
    else:
        print(f"\n❌ Error: {results.get('message', 'Unknown error')}")