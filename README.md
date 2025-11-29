# Artion Medical – AI Tender & Contract Intelligence Agent (MVP)

## 📋 Project Overview

An automated system that scrapes medical tenders, analyzes contract awards, and provides daily intelligence reports to Artion Medical (Medical Device Distributor).

**Key Capabilities:**
- Monitors 4 national tender portals + 50 hospital procurement websites
- Integrates with KIMDIS and DIAVGEIA for contract intelligence
- Filters tenders using OpenAI AI
- Generates competitor profiles using VAT numbers (ΑΦΜ)
- Produces hospital-level market share analysis
- Sends daily HTML reports at 07:00, 12:00, and 16:00
- Logs data to Google Sheets

---

## 🎯 System Capabilities

### Data Collection
- **4 National Tender Portals**: TEYD (TED/EU), Greek portal, Cyprus portal
- **50 Hospital Procurement Sites**: Direct website scraping
- **KIMDIS Integration**: Contract award data extraction
- **DIAVGEIA Integration**: Public procurement transparency data

### Intelligence Generation
- Tender detection within 24 hours
- PDF parsing and text extraction
- AI-powered tender filtering (Orthopaedics, General Surgery, Wound Care, Vascular Access)
- Supplier VAT number profiling
- Competitor contract history tracking
- Hospital-level supplier rankings

### Output
- Daily HTML email reports
- Google Sheets data logging
- CSV/JSON backups
- Strategic insights and recommendations

---

## 🏗️ Project Structure

```
scraper_hospitals/
├── src/
│   ├── scrapers/              # Data collection modules
│   │   ├── __init__.py
│   │   ├── base_scraper.py    # Base class for all scrapers
│   │   ├── tender_portals.py  # TEYD, Greek, Cyprus portals
│   │   ├── hospital_scraper.py # 50 hospital websites
│   │   ├── kimdis_scraper.py  # ΚΗΜΔΗΣ integration
│   │   └── diavgeia_scraper.py # ΔΙΑΥΓΕΙΑ integration
│   │
│   ├── ai/                     # AI & LLM processing
│   │   ├── __init__.py
│   │   ├── openai_client.py   # OpenAI API wrapper
│   │   ├── tender_classifier.py # Category filtering
│   │   ├── pdf_processor.py   # PDF extraction
│   │   └── strategy_generator.py # AI insights
│   │
│   ├── intelligence/           # Data analysis layer
│   │   ├── __init__.py
│   │   ├── competitor_profiler.py # VAT-based profiling
│   │   ├── contract_analyzer.py   # Award analysis
│   │   ├── market_share.py    # Hospital rankings
│   │   └── duplicate_detector.py  # Deduplication logic
│   │
│   ├── automation/             # Scheduling & execution
│   │   ├── __init__.py
│   │   ├── scheduler.py        # Daily automation
│   │   ├── error_handler.py    # Retry & logging
│   │   └── main.py            # Entry point
│   │
│   ├── reporting/              # Output generation
│   │   ├── __init__.py
│   │   ├── html_report.py     # HTML email template
│   │   ├── google_sheets.py   # Sheets API integration
│   │   └── email_sender.py    # Email delivery
│   │
│   └── utils/
│       ├── __init__.py
│       ├── config.py          # Config loader
│       ├── logger.py          # Logging setup
│       └── database.py        # JSON/CSV storage
│
├── config/
│   ├── config.yml             # Main configuration
│   ├── hospitals.yml          # Hospital URLs & IDs
│   ├── tenders.yml            # Tender portal URLs
│   └── categories.yml         # Medical categories mapping
│
├── docs/
│   ├── ARCHITECTURE.md        # System design
│   ├── API_GUIDE.md           # API keys & setup
│   ├── DEPLOYMENT.md          # Production setup
│   └── TROUBLESHOOTING.md     # Common issues
│
├── templates/
│   ├── email_report.html      # Daily report template
│   └── google_sheets_schema.json # Sheets structure
│
├── data/
│   ├── tenders.json           # Cached tenders
│   ├── contracts.json         # Contract awards
│   └── suppliers.json         # Supplier profiles
│
├── tests/
│   ├── test_scrapers.py
│   ├── test_ai.py
│   └── test_reporting.py
│
├── requirements.txt           # Python dependencies
├── .env.example              # Environment variables template
├── setup.py                  # Package setup
└── main.py                   # Quick start entry point
```

---

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.9+
- OpenAI API key
- Google Sheets API credentials
- Email account for reports

### 2. Installation

```bash
# Clone/download the project
cd scraper_hospitals

# Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1  # Windows PowerShell

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration

```bash
# Copy environment template
copy .env.example .env

# Edit with your credentials
# - OPENAI_API_KEY
# - GOOGLE_SHEETS_CREDENTIALS
# - EMAIL_CREDENTIALS
# - etc.

# Edit config/config.yml with your settings
```

### 4. Run System

```bash
# One-time execution
python main.py

# Scheduled execution (see automation/scheduler.py)
python src/automation/scheduler.py
```

---

## 📊 Configuration Files

### `config/config.yml`
```yaml
# Scraping settings
scraping:
  timeout: 30
  retries: 3
  retry_delay: 5

# AI settings
ai:
  model: "gpt-4"
  temperature: 0.3
  categories: ["Orthopaedics", "General Surgery", "Wound Care", "Vascular Access"]

# Email schedule
schedule:
  times: ["07:00", "12:00", "16:00"]
  timezone: "Europe/Athens"

# Google Sheets
google_sheets:
  spreadsheet_id: "YOUR_SPREADSHEET_ID"
  credentials_file: "credentials.json"
```

### `config/hospitals.yml`
```yaml
hospitals:
  - id: 1
    name: "Hospital Name"
    url: "https://hospital-procurement.gr"
    region: "Athens"
    budget_estimate: 5000000
```

---

## 🔧 Component Details

### Scrapers (`src/scrapers/`)
- **BaseScraper**: Abstract class with retry logic, error handling
- **Tender Portals**: Parse TEYD, Greek, and Cyprus portals
- **Hospital Scraper**: Distributed scraping for 50 hospitals
- **KIMDIS/DIAVGEIA**: Parse APIs and HTML for contract data

### AI Processing (`src/ai/`)
- **Tender Classifier**: Filter by medical category
- **PDF Processor**: Extract text and parse specifications
- **Strategy Generator**: Create AI insights for strategic decisions

### Intelligence (`src/intelligence/`)
- **Competitor Profiler**: Track suppliers by VAT
- **Market Share**: Hospital-level supplier rankings
- **Duplicate Detection**: Avoid reporting same tender twice

### Automation (`src/automation/`)
- **Scheduler**: Run at 07:00, 12:00, 16:00 daily
- **Error Handler**: Retry failed operations, log issues
- **Main Entry Point**: Orchestrates full pipeline

### Reporting (`src/reporting/`)
- **HTML Report**: Professional email template
- **Google Sheets**: Auto-logging of all data
- **Email Sender**: SMTP integration

---

## 📈 Output Data Fields

### Tender Data
- Tender title
- Authority / Hospital
- Product category
- Deadline
- Budget / Value
- Link + PDF summary

### Contract Awards
- Supplier name
- Supplier VAT (ΑΦΜ)
- Contract award amount
- Procurement type

### Hospital Analysis
- Hospital spend per category
- Supplier ranking per hospital
- Market share percentages

### AI Insights
- Competitor weak zones
- Switching opportunities
- Strategic recommendations

---

## 📧 Daily Report Schedule

**07:00** - Overnight tenders + overnight contract awards
**12:00** - Morning updates + market analysis
**16:00** - End-of-day summary + tomorrow forecast

---

## 🔐 Security & Privacy

- All credentials stored in `.env` (never commit)
- Google Sheets authentication via OAuth2
- API keys rotated quarterly
- No sensitive data in logs

---

## 📚 Documentation

- **ARCHITECTURE.md** - System design & data flow
- **API_GUIDE.md** - OpenAI, Google Sheets, email setup
- **DEPLOYMENT.md** - Production deployment steps
- **TROUBLESHOOTING.md** - Common issues & solutions

---

## 🛠️ Development

### Running Tests
```bash
pytest tests/
```

### Adding a New Hospital
1. Add entry to `config/hospitals.yml`
2. Update `src/scrapers/hospital_scraper.py` if custom logic needed
3. Test scraper: `python -m pytest tests/test_scrapers.py`

### Adding a New Tender Portal
1. Create scraper in `src/scrapers/tender_portals.py`
2. Extend `BaseScraper` class
3. Update `config/tenders.yml`

---

## 🤝 Support & Deployment

### First-Time Setup Support
- 45-minute training session (Zoom)
- Code walkthrough
- Configuration guidance
- Test run verification

### Ongoing Support
- Email for questions
- Monthly performance review
- Quarterly optimization session

---

## 📋 Deliverables Checklist

✅ Full codebase with modular architecture
✅ Comprehensive documentation
✅ Google Sheets template
✅ HTML email template
✅ Configuration templates
✅ Error handling & retry logic
✅ Automated scheduling
✅ Test suite
✅ Deployment guide

---

## 📞 Contact & Support

**Project Owner:** Artion Medical
**Technical Lead:** [Your Name]
**Support Email:** support@artion-medical.gr

---

## 📄 License

Proprietary - Artion Medical

---

**Last Updated:** November 29, 2025
**Version:** 1.0 MVP
