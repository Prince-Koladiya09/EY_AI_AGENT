 
# 🚀 QUICK START GUIDE

## Get Running in 5 Minutes

### Prerequisites
- Python 3.9+
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))
- Internet connection

---

## Option 1: Automated Setup (Recommended)

```bash
# 1. Run setup script
python setup.py

# 2. Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# 3. Add your API key to .env file
# Edit .env and replace: OPENAI_API_KEY=your_key_here

# 4. Run the agent
python main.py
```

---

## Option 2: Manual Setup

```bash
# 1. Create virtual environment
python -m venv venv

# 2. Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Copy .env.example to .env
cp .env.example .env

# 5. Edit .env and add your OpenAI API key
# OPENAI_API_KEY=sk-...your-key-here...

# 6. Run the agent
python main.py
```

---

## What Happens When You Run

```
🎯 HACKATHON PROJECT - PERSON 1: SALES AGENT
================================================================

🔍 Checking prerequisites...
✅ OpenAI API key found
✅ Internet connection available

🚀 Starting Sales Agent workflow...

🌍 Fetching from World Bank API...
  → Found 8 cable-related RFPs
🇺🇸 Fetching from USASpending.gov API...
  → Found 3 cable-related contracts
🇪🇺 Fetching from OpenTender API...
  → Found 5 cable-related tenders

✅ TOTAL RFPs COLLECTED: 16

🧠 STEP 2: Analyzing and enhancing RFPs...
  → Processed 16/16 RFPs
✅ Enhanced 16 RFPs

📊 STEP 3: Generating executive summary...
✅ Executive summary generated

📤 Saving outputs...
✅ 1. Handoff data for Technical Agent: data/output/for_technical_agent.json
✅ 2. Enhanced RFPs: data/output/rfps_enhanced.json
✅ 3. CSV export: data/output/rfps_analysis.csv
✅ 4. Executive report: data/output/executive_report.json
✅ 5. Markdown report: data/output/executive_report.md

================================================================
📊 EXECUTION SUMMARY
================================================================

✅ Status: SUCCESS
   Total RFPs Found: 16
   High Priority: 4
   Medium Priority: 8
   Low Priority: 4

🏆 TOP OPPORTUNITY:
   Title: Supply of 132kV XLPE Underground Power Cables for Transmission Network
   Relevance Score: 92/100
   Priority: HIGH
   Source: World Bank

💡 KEY INSIGHTS:
   Average Relevance Score: 68.5/100
   ⚠️ 4 HIGH-PRIORITY opportunities need immediate attention

➡️ NEXT STEPS:
   1. Review 'for_technical_agent.json' for Technical Agent (Person 2)
   2. Technical team should analyze specifications
   3. Begin SKU matching process

================================================================
```

---

## Output Files Explained

### 1. `for_technical_agent.json` ⭐ PRIMARY DELIVERABLE
This is what Person 2 (Technical Agent) needs:
```json
{
  "metadata": {
    "from_agent": "Sales Agent (Person 1)",
    "to_agent": "Technical Agent (Person 2)",
    "total_rfps": 16
  },
  "rfps": [
    {
      "rfp_id": "RFP_001",
      "title": "Supply of 132kV Cables",
      "relevance_score": 92,
      "priority": "HIGH",
      "key_requirements": [...]
    }
  ]
}
```

### 2. `rfps_enhanced.json`
Complete analysis with all metadata.

### 3. `rfps_analysis.csv`
Spreadsheet for business review.

### 4. `executive_report.json` & `executive_report.md`
Summary for management.

---

## Testing Components

Before running the full agent, test individual components:

```bash
# Test all components
python test_agent.py

# Test individual modules
python tools/api_client.py
python tools/text_processor.py
python utils/summarizer.py
```

---

## Troubleshooting

### ❌ "OPENAI_API_KEY not found"
**Fix**: Edit `.env` file and add your key:
```
OPENAI_API_KEY=sk-your-actual-key-here
```

### ❌ "No RFPs found"
**Possible causes**:
1. Internet connection issue
2. APIs temporarily down
3. Rate limiting

**Fix**: Wait a few minutes and try again. Check internet connection.

### ❌ "ModuleNotFoundError"
**Fix**: Make sure you're in the virtual environment and installed dependencies:
```bash
pip install -r requirements.txt
```

---

## Configuration

Edit `.env` to customize:

```ini
# Required
OPENAI_API_KEY=your_key_here

# Optional
DAYS_AHEAD=90                    # RFP deadline window (days)
MIN_RELEVANCE_SCORE=40          # Minimum score to include
MAX_RFPS_PER_SOURCE=10          # Limit per API
REQUEST_DELAY=2.0               # Seconds between API calls
GENERATE_CSV=true               # Create CSV export
GENERATE_REPORT=true            # Create reports
```

---

## Next Steps After Running

1. **Review Outputs**
   - Open `data/output/for_technical_agent.json`
   - Check `data/output/rfps_analysis.csv` in Excel

2. **Hand Off to Person 2**
   - Share `for_technical_agent.json`
   - Person 2 will match requirements to SKUs

3. **Business Review**
   - Share `executive_report.md` with management
   - Discuss top opportunities

---

## Project Structure

```
rfp-sales-agent/
├── main.py              ← START HERE
├── test_agent.py        ← Test components
├── setup.py            ← Automated setup
├── .env                ← Your config (create this)
│
├── agents/
│   └── sales_agent.py   ← CrewAI agent
├── tools/
│   ├── api_client.py    ← Fetch RFPs
│   └── text_processor.py ← Analyze text
├── utils/
│   ├── summarizer.py    ← Enhance RFPs
│   └── formatters.py    ← Save outputs
│
└── data/
    └── output/          ← Results go here
```

---

## Important Notes

### ⚠️ API Keys
- **Never commit** your `.env` file to Git
- Keep your OpenAI API key secret
- Costs: ~$0.10-0.50 per run (depending on RFPs found)

### ⚠️ Rate Limits
- Public APIs have rate limits
- Default delay: 2 seconds between requests
- Increase if getting rate-limited

### ⚠️ Data Quality
- RFPs come from real public APIs
- Quality varies by source
- Some fields may be incomplete

---

## Getting Help

1. **Read Documentation**:
   - `README.md` - Complete guide
   - `EXPLANATION.md` - Code walkthrough

2. **Check Logs**:
   - `data/logs/agent.log` - Detailed execution log

3. **Run Tests**:
   ```bash
   python test_agent.py
   ```

---

## Success Criteria ✅

You know it's working when you see:

✅ "✅ Status: SUCCESS"  
✅ Files created in `data/output/`  
✅ `for_technical_agent.json` contains RFPs  
✅ CSV file opens in Excel  
✅ Relevance scores calculated  

---

## Demo Talking Points

When presenting:

1. **Problem**: Manual RFP monitoring is time-consuming
2. **Solution**: AI agent automates detection and analysis
3. **Demo**: Show running `python main.py`
4. **Results**: Show `executive_report.md`
5. **Handoff**: Show `for_technical_agent.json` for Person 2

---

**Ready? Run `python main.py` and let the agent work! 🚀**