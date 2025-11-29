# Technical Specification
# Artion Medical – AI Tender & Contract Intelligence Agent (MVP)

## 1. System Architecture Overview

### 1.1 Layered Architecture

```
┌─────────────────────────────────────────────────────┐
│          OUTPUT LAYER                               │
│  (HTML Reports, Google Sheets, Email, CSV/JSON)    │
└─────────────────────────────────────────────────────┘
                        ↑
┌─────────────────────────────────────────────────────┐
│          AUTOMATION LAYER                           │
│  (Scheduling, Error Handling, Retry Logic)          │
└─────────────────────────────────────────────────────┘
                        ↑
┌─────────────────────────────────────────────────────┐
│          DATA INTELLIGENCE LAYER                    │
│  (Competitor Profiling, Market Share, Dedup)       │
└─────────────────────────────────────────────────────┘
                        ↑
┌─────────────────────────────────────────────────────┐
│          AI PROCESSING LAYER                        │
│  (OpenAI Classification, PDF Summarization)         │
└─────────────────────────────────────────────────────┘
                        ↑
┌─────────────────────────────────────────────────────┐
│          DATA COLLECTION LAYER                      │
│  (Scrapers: Tenders, Hospitals, KIMDIS, DIAVGEIA)  │
└─────────────────────────────────────────────────────┘
```

### 1.2 Data Flow

```
1. COLLECTION: Scrapers fetch new data from 6 sources
   ├─ TEYD (TED/EU)
   ├─ Greek Tender Portal
   ├─ Cyprus Tender Portal
   ├─ 50 Hospital Websites
   ├─ KIMDIS API
   └─ DIAVGEIA API

2. AI PROCESSING: Filter & extract using OpenAI
   ├─ Classify by category (Ortho, Surgery, Wound, Vascular)
   ├─ Extract structured data
   ├─ Summarize PDFs
   └─ Calculate relevance score

3. INTELLIGENCE: Analyze & deduplicate
   ├─ Group by supplier VAT
   ├─ Calculate hospital market share
   ├─ Rank suppliers per hospital
   ├─ Detect anomalies
   └─ Track competitor trends

4. OUTPUT: Generate & deliver reports
   ├─ Compile HTML email
   ├─ Log to Google Sheets
   ├─ Backup to CSV/JSON
   └─ Send at scheduled times
```

---

## 2. Functional Requirements (Detailed)

### 2.1 Tender Monitoring

**Input:** Tenders from 4 portals
**Output:** Structured tender records

**Requirements:**
- Detect new tenders within 24 hours (success rate >95%)
- Extract fields:
  - Tender ID (unique identifier)
  - Title
  - Authority/Hospital
  - Category (auto-classified)
  - Deadline (parse date)
  - Budget value
  - Tender URL
  - PDF link (if available)
  - Description text
- Download PDFs
- Parse PDF text (pypdf2 or pdfplumber)
- Detect file encoding issues
- Retry failed downloads (exponential backoff)

**Error Handling:**
- Log unparseable PDFs with error details
- Skip corrupted files, continue processing
- Alert on >5 consecutive failures for a portal

### 2.2 KIMDIS Integration

**Input:** KIMDIS database/API
**Output:** Contract award records

**Requirements:**
- Retrieve all awarded contracts for healthcare
- Extract per contract:
  - Contract ID
  - Supplier name
  - Supplier VAT (ΑΦΜ)
  - Contract amount (net of VAT)
  - Award date
  - Procurement type (open, restricted, negotiated)
  - Product category
  - Awarding authority
  - Contract duration
  - Payment terms

**Implementation:**
- Check if KIMDIS has public API → use API
- If API unavailable → use web scraping
- Daily full sync + hourly incremental updates
- Duplicate detection by contract ID

### 2.3 Supplier Intelligence

**Input:** KIMDIS data + VAT profiles
**Output:** Supplier profiles

**Requirements:**
- Group all contracts by supplier VAT (ΑΦΜ)
- Calculate per supplier:
  - Total awarded contracts (count)
  - Total awarded value (€)
  - Active hospitals (list)
  - Category strengths (spend per category)
  - Win rate (contracts vs. tenders)
  - Average contract value
  - Recent activity (last 30/60/90 days)

**Intelligence:**
- Identify dominant suppliers per category
- Detect supplier growth/decline trends
- Flag new market entrants
- Calculate supplier concentration risk

### 2.4 Hospital Market Share Analysis

**Scope:** 25+ hospitals (configurable)

**Requirements per hospital:**
- Supplier ranking (by spend)
- Spend by category (Ortho, Surgery, Wound, Vascular)
- % spend per supplier
- Top 3 suppliers
- % fragmentation (Herfindahl index)
- Budget trends (MoM, YoY)
- Anomalies (unusual behavior)

**Output Format:**
```json
{
  "hospital_id": "1",
  "hospital_name": "Hospital Athens",
  "analysis_date": "2025-11-29",
  "total_spend": 5000000,
  "suppliers": [
    {
      "vat": "123456789",
      "name": "Supplier A",
      "spend": 1500000,
      "percentage": 30,
      "contracts": 15,
      "categories": {"Orthopaedics": 800000, "Wound Care": 700000}
    }
  ],
  "category_spend": {
    "Orthopaedics": 2000000,
    "General Surgery": 1500000,
    "Wound Care": 1000000,
    "Vascular Access": 500000
  }
}
```

### 2.5 Daily Report

**Delivery Times:** 07:00, 12:00, 16:00 (Europe/Athens timezone)

**Contents:**

1. **New Tenders Summary** (Last 24h)
   - Count by portal
   - Count by category
   - Top 5 opportunities
   - Deadline alerts (< 7 days)

2. **Contract Awards** (Last 24h)
   - New contract awards
   - Supplier rankings
   - Category insights

3. **Hospital Analysis**
   - Spend trends (MoM, YoY)
   - Supplier rankings per hospital
   - Anomalies & opportunities

4. **Competitor Intelligence**
   - Supplier wins/losses
   - Market share changes
   - New supplier entry alerts

5. **AI Strategic Insights**
   - Recommended hospitals (low Artion Market Share)
   - Supplier switching opportunities
   - Category trends & forecasts
   - Competitive weak zones

---

## 3. Technical Implementation Details

### 3.1 Data Collection Layer

**BaseScraper Abstract Class**

```python
class BaseScraper:
    def __init__(self, timeout=30, retries=3):
        self.timeout = timeout
        self.retries = retries
    
    def fetch(self, url) -> dict:
        """Fetch with retry logic and error handling"""
        
    def parse(self, content) -> list:
        """Parse and extract data"""
        
    def validate(self, record) -> bool:
        """Validate extracted record"""
```

**Scraper Implementations:**

1. **TenderPortalScraper** (TEYD, Greek, Cyprus)
   - Method: BeautifulSoup + Requests
   - Frequency: Every 6 hours
   - Fields: Title, Authority, Value, Deadline, URL, PDF
   - Pagination: Handle multi-page results

2. **HospitalScraper** (50 websites)
   - Method: Selenium or Playwright (JavaScript-heavy sites)
   - Frequency: Daily
   - Fields: Tender/RFQ ID, Category, Amount, Deadline
   - Parallel processing: 5-10 concurrent threads

3. **KIMDISIntegration**
   - Try API first, fall back to scraping
   - Fields: Contract ID, Supplier, VAT, Amount, Award Date
   - Frequency: Daily full sync + hourly updates

4. **DIAVGEIAIntegration**
   - Public API integration (preferred)
   - Fields: Decision ID, Decision text, Authority, Amount
   - Frequency: Daily

**Error Handling:**
```
Connection error → Retry with exponential backoff (5s, 15s, 45s)
Parse error → Log error, skip record, continue
Timeout → Retry up to N times
404/403 → Log and alert if unexpected
```

### 3.2 AI Processing Layer

**OpenAI Integration**

**Tender Classification (GPT-4)**

```python
prompt = f"""
Classify the following tender into medical categories.

Tender Text:
{tender_text}

Categories:
1. Orthopaedics
2. General Surgery
3. Wound Care
4. Vascular Access
5. Other/Not Medical

Respond in JSON:
{{
  "primary_category": "string",
  "secondary_categories": ["string"],
  "relevance_score": 0.0-1.0,
  "key_products": ["string"],
  "confidence": 0.0-1.0
}}
"""

response = client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": prompt}],
    response_format={"type": "json_object"},
    temperature=0.3
)
```

**PDF Summarization (GPT-4)**

```python
pdf_text = extract_pdf_text(pdf_path)  # PyPDF2 or pdfplumber

summary_prompt = f"""
Summarize the following tender PDF in 100-200 words.
Focus on: products, specifications, quantities, deadlines, evaluation criteria.

PDF Text:
{pdf_text[:2000]}...

Provide JSON:
{{
  "summary": "string",
  "key_specs": ["string"],
  "quantities": ["string"],
  "evaluation_criteria": ["string"]
}}
"""
```

**Strategy Generation (GPT-4)**

```python
strategy_prompt = f"""
Based on Artion Medical's supplier data, KIMDIS awards, and hospital analysis,
generate 3-5 strategic recommendations.

Data:
- Top competitors: {competitors}
- Weak hospital zones: {weak_hospitals}
- Category trends: {category_trends}
- Recent losses: {losses}

Provide JSON:
{{
  "recommendations": [
    {{
      "target": "Hospital Name",
      "opportunity": "string",
      "estimated_value": number,
      "competitor": "string"
    }}
  ],
  "key_insights": ["string"]
}}
"""
```

### 3.3 Data Intelligence Layer

**Deduplication Logic**

```python
def is_duplicate(tender_new, tender_existing):
    # Exact match on tender ID
    if tender_new['id'] == tender_existing['id']:
        return True
    
    # Fuzzy match on title + authority + date
    title_sim = difflib.SequenceMatcher(
        None, 
        tender_new['title'], 
        tender_existing['title']
    ).ratio()
    
    if (title_sim > 0.85 and 
        tender_new['authority'] == tender_existing['authority'] and
        abs((tender_new['date'] - tender_existing['date']).days) < 7):
        return True
    
    return False
```

**Market Share Calculation**

```python
def calculate_hospital_market_share(hospital_id):
    contracts = get_contracts_for_hospital(hospital_id)
    
    suppliers = {}
    total_spend = 0
    
    for contract in contracts:
        vat = contract['supplier_vat']
        amount = contract['contract_amount']
        
        if vat not in suppliers:
            suppliers[vat] = {
                'name': contract['supplier_name'],
                'spend': 0,
                'contracts': 0
            }
        
        suppliers[vat]['spend'] += amount
        suppliers[vat]['contracts'] += 1
        total_spend += amount
    
    # Calculate percentages
    for vat, data in suppliers.items():
        data['percentage'] = (data['spend'] / total_spend) * 100
    
    # Sort by spend
    return sorted(suppliers.items(), key=lambda x: x[1]['spend'], reverse=True)
```

### 3.4 Automation Layer

**Scheduler Setup**

**Option A: APScheduler (Python-based)**
```python
from apscheduler.schedulers.background import BackgroundScheduler

scheduler = BackgroundScheduler()
scheduler.add_job(
    run_pipeline,
    'cron',
    hour='7,12,16',
    minute=0,
    timezone='Europe/Athens'
)
scheduler.start()
```

**Option B: Windows Task Scheduler (Production)**
- Create task to run: `python main.py`
- Trigger: Daily at 07:00, 12:00, 16:00
- Retry on failure: 3 times (15-min intervals)

**Option C: n8n Workflow (Recommended)**
- Visual scheduling
- Error notifications
- Easy to modify without code changes
- Logging dashboard

**Error Handling & Retry Logic**

```python
def retry_with_backoff(func, max_retries=3):
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # 1s, 2s, 4s
                logger.warning(f"Retry {attempt+1}/{max_retries}: {e}")
                time.sleep(wait_time)
            else:
                logger.error(f"Failed after {max_retries} retries: {e}")
                raise
```

### 3.5 Reporting Layer

**Google Sheets Integration**

```python
from google.oauth2.service_account import Credentials
from google.auth.transport.requests import Request

# Authentication
creds = Credentials.from_service_account_file('credentials.json')

# Append to sheet
def append_to_sheet(sheet_id, sheet_name, values):
    body = {
        'values': [values]
    }
    service.spreadsheets().values().append(
        spreadsheetId=sheet_id,
        range=sheet_name,
        valueInputOption='RAW',
        body=body
    ).execute()
```

**HTML Email Template**

```html
<!DOCTYPE html>
<html>
<head>
    <style>
        body { font-family: Arial, sans-serif; }
        .header { background: #0066cc; color: white; padding: 20px; }
        .section { margin: 20px 0; }
        table { width: 100%; border-collapse: collapse; }
        th { background: #f0f0f0; padding: 10px; text-align: left; }
        td { padding: 10px; border-bottom: 1px solid #ddd; }
    </style>
</head>
<body>
    <div class="header">
        <h1>Artion Medical - Tender Intelligence Report</h1>
        <p>Generated: {{ report_date }} at {{ report_time }}</p>
    </div>
    
    <div class="section">
        <h2>📊 New Tenders (Last 24h)</h2>
        <table>
            <tr><th>Title</th><th>Hospital</th><th>Category</th><th>Deadline</th><th>Budget</th></tr>
            {% for tender in tenders %}
            <tr>
                <td><a href="{{ tender.url }}">{{ tender.title }}</a></td>
                <td>{{ tender.hospital }}</td>
                <td>{{ tender.category }}</td>
                <td>{{ tender.deadline }}</td>
                <td>€{{ tender.budget }}</td>
            </tr>
            {% endfor %}
        </table>
    </div>
    
    <!-- More sections -->
</body>
</html>
```

---

## 4. Database Schema (Local JSON)

### `data/tenders.json`
```json
{
  "tenders": [
    {
      "id": "TEYD-2025-001",
      "title": "Orthopaedic Implants Supply",
      "source": "TEYD",
      "authority": "Hospital Athens",
      "category": "Orthopaedics",
      "deadline": "2025-12-31",
      "budget": 100000,
      "url": "https://ted.europa.eu/...",
      "pdf_url": "https://...",
      "description": "...",
      "created_at": "2025-11-29T10:00:00Z",
      "processed": true,
      "ai_category": "Orthopaedics",
      "relevance_score": 0.95,
      "imported_at": "2025-11-29T10:30:00Z"
    }
  ]
}
```

### `data/contracts.json`
```json
{
  "contracts": [
    {
      "id": "KIMDIS-2025-001",
      "supplier_name": "Supplier A",
      "supplier_vat": "123456789",
      "supplier_country": "GR",
      "contract_amount": 50000,
      "award_date": "2025-11-29",
      "authority": "Hospital Athens",
      "procurement_type": "open",
      "category": "Orthopaedics",
      "contract_duration_months": 12,
      "payment_terms": "Net 30"
    }
  ]
}
```

### `data/suppliers.json`
```json
{
  "suppliers": [
    {
      "vat": "123456789",
      "name": "Supplier A",
      "country": "GR",
      "total_contracts": 25,
      "total_spend": 1500000,
      "hospitals": ["Hospital A", "Hospital B"],
      "categories": {
        "Orthopaedics": 800000,
        "Wound Care": 700000
      },
      "last_updated": "2025-11-29T16:00:00Z"
    }
  ]
}
```

---

## 5. Configuration Schema

### `config/config.yml`
```yaml
# Scraping Configuration
scraping:
  general:
    timeout: 30
    retries: 3
    retry_delay: 5
    user_agent: "Mozilla/5.0..."
  
  tender_portals:
    teyd:
      enabled: true
      frequency: "*/6 * * * *"  # Every 6 hours
      url: "https://ted.europa.eu/..."
      
    greek_portal:
      enabled: true
      frequency: "*/6 * * * *"
      url: "https://epsilon.eeae.gr/..."
      
    cyprus_portal:
      enabled: true
      frequency: "*/6 * * * *"
      url: "https://..."
  
  hospitals:
    enabled: true
    frequency: "0 2 * * *"  # Daily 2 AM
    parallel_threads: 5
    
  kimdis:
    enabled: true
    frequency: "0 3 * * *"  # Daily 3 AM
    
  diavgeia:
    enabled: true
    frequency: "0 4 * * *"  # Daily 4 AM

# AI Configuration
ai:
  openai:
    api_key: "${OPENAI_API_KEY}"
    model: "gpt-4"
    temperature: 0.3
    max_tokens: 2000
  
  categories:
    - "Orthopaedics"
    - "General Surgery"
    - "Wound Care"
    - "Vascular Access"
  
  pdf_processing:
    enabled: true
    max_pages: 10

# Reporting
reporting:
  schedule:
    times: ["07:00", "12:00", "16:00"]
    timezone: "Europe/Athens"
  
  email:
    from: "reports@artion-medical.gr"
    smtp_server: "${EMAIL_SMTP}"
    smtp_port: 587
    username: "${EMAIL_USERNAME}"
    password: "${EMAIL_PASSWORD}"
  
  google_sheets:
    enabled: true
    spreadsheet_id: "${GOOGLE_SHEETS_ID}"
    credentials_file: "credentials.json"
  
  backup:
    enabled: true
    format: "json"  # or "csv"
    path: "./data/backups/"

# Logging
logging:
  level: "INFO"
  file: "./logs/app.log"
  max_size: "10MB"
  backup_count: 5
```

---

## 6. API Keys & Credentials Required

| Service | API Type | Purpose | How to Get |
|---------|----------|---------|-----------|
| OpenAI | REST API | Tender classification, PDF summarization | https://platform.openai.com/api-keys |
| Google Sheets | OAuth2 | Data logging | Google Cloud Console → Service Account |
| Gmail/SMTP | Credentials | Email delivery | Gmail App Password or SMTP relay |
| KIMDIS | API/Scraping | Contract awards | Check if public API available |
| DIAVGEIA | API | Public tenders | https://diavgeia.gov.gr API docs |

---

## 7. Non-Functional Requirements

| Requirement | Target | Implementation |
|------------|--------|-----------------|
| **Availability** | 99% uptime | Retry logic, error alerts |
| **Performance** | < 30 min pipeline | Parallel scraping, caching |
| **Scalability** | 50→200 hospitals | Thread/process pooling |
| **Accuracy** | > 95% tender classification | AI tuning, manual review |
| **Reliability** | No data loss | Transactions, backups |
| **Maintainability** | < 30 min onboarding | Clear docs, modular code |

---

## 8. Testing Strategy

### Unit Tests
```python
def test_tender_classification():
    """Verify AI correctly classifies tenders"""
    
def test_deduplication():
    """Verify duplicate detection logic"""
    
def test_market_share_calculation():
    """Verify hospital analysis calculations"""
```

### Integration Tests
```python
def test_scraper_to_sheets():
    """Verify end-to-end scraping and logging"""
    
def test_pdf_extraction():
    """Verify PDF parsing works"""
```

### Performance Tests
```python
def test_pipeline_runtime():
    """Verify pipeline completes in < 30 minutes"""
    
def test_concurrent_scraping():
    """Verify parallel hospital scraping"""
```

---

## 9. Deployment Checklist

- [ ] Python 3.9+ environment configured
- [ ] All API keys obtained & stored in `.env`
- [ ] Google Sheets template created
- [ ] Email SMTP configured & tested
- [ ] Cron/Task Scheduler configured
- [ ] Test run completed successfully
- [ ] Backups configured
- [ ] Logging verified
- [ ] Error alerts enabled
- [ ] Stakeholder notification configured

---

**Document Version:** 1.0 MVP
**Last Updated:** November 29, 2025
