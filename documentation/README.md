 
# RFP Sales Agent - Person 1

**Hackathon Project: AI-Powered RFP Detection & Summarization**

This is the implementation of **Person 1's responsibilities** from the hackathon task distribution: building an AI agent for detecting, analyzing, and summarizing B2B RFPs in the wires and cables manufacturing industry.

---

## 🎯 Project Overview

### What This Agent Does

The Sales Agent automates the process of:

1. **RFP Detection**: Scans multiple public procurement APIs to find relevant RFPs
2. **Filtering**: Identifies RFPs related to wires, cables, and electrical infrastructure
3. **Analysis**: Scores each RFP for relevance to your business (0-100 scale)
4. **Prioritization**: Categorizes RFPs as HIGH/MEDIUM/LOW priority
5. **Summarization**: Generates concise summaries and extracts key requirements
6. **Handoff**: Prepares structured data for the Technical Agent (Person 2)

### Technology Stack

- **AI Framework**: CrewAI (multi-agent orchestration)
- **LLM**: OpenAI GPT (via CrewAI)
- **Data Sources**: World Bank API, USASpending.gov, OpenTender EU
- **Language**: Python 3.9+
- **Key Libraries**: crewai, requests, beautifulsoup4, pandas

---

## 📁 Project Structure

```
rfp-sales-agent/
├── agents/
│   ├── sales_agent.py          # CrewAI Sales Agent implementation
│   └── agent_config.yaml       # Agent configurations
├── tools/
│   ├── api_client.py           # Real API client for fetching RFPs
│   └── text_processor.py       # Text analysis and scoring
├── utils/
│   ├── summarizer.py           # Enhanced RFP summarization
│   └── formatters.py           # Output formatting (JSON, CSV, reports)
├── data/
│   ├── output/                 # Generated outputs
│   └── logs/                   # Application logs
├── .env                        # Environment configuration (create this)
├── .env.example               # Example environment file
├── config.py                  # Central configuration
├── requirements.txt           # Python dependencies
├── main.py                    # Main entry point
└── README.md                  # This file
```

---

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.9 or higher
- OpenAI API key (required for CrewAI)
- Internet connection (for API calls)

### 2. Installation

```bash
# Clone or download the project
cd rfp-sales-agent

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:

```ini
# REQUIRED
OPENAI_API_KEY=your_openai_api_key_here

# Optional settings
USE_SAMPLE_DATA=false
API_MODE=real_only
AGENT_VERBOSE=true
DAYS_AHEAD=90
MIN_RELEVANCE_SCORE=40
```

### 4. Run the Agent

```bash
python main.py
```

The agent will:
1. Fetch RFPs from public APIs
2. Analyze and score each RFP
3. Generate outputs in `data/output/`

---

## 📊 Outputs

The agent generates several output files:

### 1. **for_technical_agent.json** (Primary Deliverable)
Structured data for Person 2 (Technical Agent) containing:
- RFP ID, title, deadline
- Relevance scores and priorities
- Key requirements extracted
- Summary and insights

**This is the file Person 2 will use for SKU matching.**

### 2. **rfps_enhanced.json**
Complete analysis with all metadata:
- Original RFP data
- Relevance scores
- Categories and priorities
- Extracted requirements
- Insights and recommendations

### 3. **rfps_analysis.csv**
Spreadsheet format for easy review:
- Sortable columns
- Filter by priority, source, country
- Quick overview of all opportunities

### 4. **executive_report.json & .md**
Executive summary including:
- Statistics (total RFPs, priority distribution)
- Top 5 opportunities
- Recommendations
- Source and category breakdowns

---

## 🔧 Configuration Options

Edit `config.py` or `.env` to customize:

### API Settings
```python
REQUEST_DELAY = 2.0        # Seconds between API calls
MAX_RETRIES = 3           # Retry failed requests
TIMEOUT_SECONDS = 30      # Request timeout
```

### RFP Detection
```python
DAYS_AHEAD = 90           # Only RFPs due within 90 days
MIN_RELEVANCE_SCORE = 40  # Minimum score to include
MAX_RFPS_PER_SOURCE = 10  # Limit per API
```

### Output Options
```python
GENERATE_CSV = True       # Create CSV export
GENERATE_REPORT = True    # Create executive report
OUTPUT_FORMAT = 'json'    # Primary format
```

---

## 🎓 How It Works

### 1. RFP Detection
The agent queries multiple APIs:
- **World Bank**: Infrastructure and development projects
- **USASpending.gov**: US federal contracts
- **OpenTender**: European Union public tenders

### 2. Filtering
Uses keyword matching to find cable-related RFPs:
```python
CABLE_KEYWORDS = [
    'cable', 'wire', 'electrical', 'power line',
    'transmission', 'fiber optic', '132kv', 'xlpe'
]
```

### 3. Scoring Algorithm
Calculates relevance score (0-100) based on:
- **Keyword matching** (40 points): Priority keywords like "132kV", "XLPE"
- **Technical specs** (25 points): Voltage, length, standards
- **Value indicators** (15 points): Project value disclosed
- **Source credibility** (10 points): World Bank, government sources
- **Deadline timing** (10 points): Optimal 30-60 days out

### 4. Requirement Extraction
Identifies key specifications:
- Voltage levels (11kV, 33kV, 132kV, etc.)
- Cable lengths (km)
- Standards (IEC, ASTM)
- Materials (copper, aluminum, XLPE)

### 5. Categorization
Classifies into product types:
- High voltage power cables
- Medium/low voltage cables
- Fiber optic cables
- Coaxial cables
- Control cables

---

## 🔍 Example Output

### Sample RFP Analysis

```json
{
  "rfp_id": "RFP_001",
  "title": "Supply of 132kV XLPE Underground Power Cables",
  "relevance_score": 92,
  "priority": "HIGH",
  "category": "high_voltage_power",
  "key_requirements": [
    {"type": "voltage", "value": "132 kV", "priority": "HIGH"},
    {"type": "length", "value": "50 km", "priority": "MEDIUM"},
    {"type": "standard", "value": "IEC 60840", "priority": "MEDIUM"},
    {"type": "material", "value": "COPPER", "priority": "HIGH"}
  ],
  "estimated_value": "USD 2,500,000",
  "deadline_info": {
    "days_remaining": 60,
    "urgency": "MODERATE"
  },
  "insights": {
    "recommendation": "PURSUE - High alignment with capabilities",
    "action_items": [
      "Technical team review specifications",
      "Pricing team prepare cost estimate",
      "Begin proposal preparation"
    ]
  }
}
```

---

## 🤝 Integration with Other Agents

### Handoff to Person 2 (Technical Agent)

The **for_technical_agent.json** file contains:

```json
{
  "metadata": {
    "from_agent": "Sales Agent (Person 1)",
    "to_agent": "Technical Agent (Person 2)",
    "total_rfps": 15,
    "next_steps": [
      "Parse technical specifications",
      "Match to product SKUs",
      "Generate spec comparison table"
    ]
  },
  "rfps": [...]
}
```

Person 2 will:
1. Read this JSON file
2. Extract technical requirements
3. Match requirements to SKU database using embeddings
4. Generate SKU recommendations with match percentages

---

## 📝 Logging

Logs are saved to `data/logs/agent.log`:

```
2025-01-15 10:30:15 - INFO - Initializing Sales Agent...
2025-01-15 10:30:20 - INFO - Fetching from World Bank API...
2025-01-15 10:30:25 - INFO - Found 12 cable-related RFPs
2025-01-15 10:30:30 - INFO - Enhanced 12 RFPs
2025-01-15 10:30:35 - INFO - Saved handoff data: data/output/for_technical_agent.json
```

---

## 🐛 Troubleshooting

### No RFPs Found
**Problem**: Agent returns 0 RFPs
**Solutions**:
1. Check internet connection
2. Verify APIs are accessible (may have rate limits)
3. Try broader search terms in `config.py`
4. Check API status pages

### OpenAI API Error
**Problem**: "OpenAI API key not found"
**Solution**: Add `OPENAI_API_KEY=your_key` to `.env` file

### Import Errors
**Problem**: "ModuleNotFoundError"
**Solution**: 
```bash
pip install -r requirements.txt
```

### Rate Limiting
**Problem**: "429 Too Many Requests"
**Solution**: Increase `REQUEST_DELAY` in config.py

---

## 🧪 Testing

Test individual components:

```bash
# Test API client
python tools/api_client.py

# Test text processor
python tools/text_processor.py

# Test summarizer
python utils/summarizer.py

# Test agent (requires API key)
python agents/sales_agent.py
```

---

## 📦 Dependencies

Key libraries and their purposes:

- **crewai**: Multi-agent AI framework
- **langchain**: LLM integration
- **requests**: HTTP client for APIs
- **beautifulsoup4**: HTML parsing (for backup scraping)
- **pandas**: Data manipulation and CSV export
- **python-dotenv**: Environment variable management

See `requirements.txt` for complete list.

---

## 🎯 Success Criteria

This agent successfully completes Person 1's responsibilities when:

✅ Scans multiple RFP sources automatically  
✅ Identifies relevant cable/wire RFPs  
✅ Scores and prioritizes each opportunity  
✅ Extracts key technical requirements  
✅ Generates structured JSON for Person 2  
✅ Produces executive summary for management

---

## 📧 Support & Next Steps

### For Person 2 (Technical Agent):
- Use `for_technical_agent.json` as input
- Focus on the `key_requirements` field
- Match requirements to your SKU database
- Return top 3 SKUs with match percentages

### For Person 3 (Pricing Agent):
- Wait for Person 2's SKU recommendations
- Use SKU data to calculate pricing
- Consider material costs, service, and testing

### For Person 4 (Main Orchestrator):
- Integrate all three agents' outputs
- Generate final RFP response document
- Prepare presentation materials

---

## 📜 License

Hackathon Project - Educational Purpose

---

## 🏆 Acknowledgments

- **Hackathon Organizers**: For the challenge definition
- **CrewAI Team**: For the multi-agent framework
- **Public API Providers**: World Bank, USASpending.gov, OpenTender

---

**Built with ❤️ for the Hackathon**

*Person 1 - Sales Agent Lead*