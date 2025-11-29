# Artion Medical – Tender Intelligence System
# SETUP & INSTALLATION GUIDE

## Quick Start (5 minutes)

### 1. Prerequisites
- Python 3.9 or higher
- pip (Python package manager)
- Git (optional, for version control)

### 2. Clone/Download Project
```bash
# If using git
git clone https://github.com/juliaamirbekyan/scraper_hospitals.git
cd scraper_hospitals

# OR if downloading as ZIP
# Extract the folder and navigate to it
cd scraper_hospitals
```

### 3. Create Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

For browser automation (optional):
```bash
pip install playwright
playwright install
```

### 5. Configure Environment

Copy the example environment file:
```bash
copy .env.example .env   # Windows
cp .env.example .env     # macOS/Linux
```

Edit `.env` with your actual credentials:
```
OPENAI_API_KEY=sk-your-key-here
GOOGLE_SHEETS_ID=your-spreadsheet-id
EMAIL_SMTP=smtp.gmail.com
EMAIL_USERNAME=your-email@gmail.com
EMAIL_PASSWORD=your-app-password
```

### 6. Configure System

Edit `config/config.yml` with your settings:
- Hospital URLs (already configured for 26 Greek hospitals)
- Tender portal URLs
- Email recipients
- Report schedule times

### 7. Set Up Google Sheets (Optional)

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable Google Sheets API
4. Create Service Account
5. Download JSON credentials
6. Save as `config/google_credentials.json`
7. Share your Google Sheet with the service account email

### 8. First Run

Run once to test:
```bash
python main.py --run-once
```

Check `logs/app.log` for output.

If successful, start the scheduler:
```bash
python main.py --schedule
```

---

## Detailed Configuration

### API Keys

**OpenAI API:**
1. Sign up at https://platform.openai.com/
2. Create API key at https://platform.openai.com/api-keys/
3. Add to `.env`: `OPENAI_API_KEY=sk-...`

**Gmail (Email Reports):**
1. Enable 2-step verification in Google Account
2. Generate App Password: https://myaccount.google.com/apppasswords
3. Add to `.env`: `EMAIL_PASSWORD=your-app-password`

### Hospital Configuration

Edit `config/hospitals.yml` to add/remove hospitals:
```yaml
- id: 27
  name: "Hospital Name (Greek)"
  english_name: "Hospital Name"
  city: "City"
  procurement_url: "https://hospital-website.gr/procurement"
```

### Report Scheduling

Edit `config/config.yml` to change report times:
```yaml
reporting:
  schedule:
    times: ["07:00", "12:00", "16:00"]  # 24-hour format
    timezone: "Europe/Athens"
```

---

## Deployment Options

### Option A: Windows Task Scheduler (Recommended)

1. Open Task Scheduler (Win+R → `taskschd.msc`)
2. Create Basic Task
3. Set trigger: Daily, repeat every day
4. Set action:
   ```
   Program: C:\Users\...\venv\Scripts\python.exe
   Arguments: main.py --run-once
   ```
5. Set multiple tasks for each report time (07:00, 12:00, 16:00)

### Option B: cron (Linux/macOS)

```bash
# Open crontab editor
crontab -e

# Add these lines (replace paths accordingly)
0 7 * * * cd /path/to/scraper_hospitals && /path/to/venv/bin/python main.py --run-once
0 12 * * * cd /path/to/scraper_hospitals && /path/to/venv/bin/python main.py --run-once
0 16 * * * cd /path/to/scraper_hospitals && /path/to/venv/bin/python main.py --run-once
```

### Option C: Background Process (Development)

```bash
# Start scheduler in background
python main.py --schedule &

# To stop: find PID and kill it
ps aux | grep main.py
kill <PID>
```

### Option D: Docker (Production)

Create `Dockerfile`:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD ["python", "main.py", "--schedule"]
```

Build and run:
```bash
docker build -t artion-tender . 
docker run -d --name artion-tender artion-tender
```

---

## Testing

### Run Unit Tests
```bash
pytest tests/ -v
```

### Test Individual Components

**Test Tender Scraper:**
```bash
python -c "from src.scrapers import TenderPortalScraper; s = TenderPortalScraper(); print('OK')"
```

**Test AI Classification:**
```bash
python -c "from src.ai import OpenAIClient; c = OpenAIClient(); print('OK')"
```

**Test Scheduler:**
```bash
python main.py --run-once
```

---

## Troubleshooting

### Issue: "API key not found"
- Verify `.env` file exists in project root
- Verify `OPENAI_API_KEY` is set correctly
- Check no extra spaces or quotes in `.env`

### Issue: "ModuleNotFoundError"
- Verify virtual environment is activated
- Run `pip install -r requirements.txt` again
- Check Python version: `python --version` (needs 3.9+)

### Issue: "No module named 'playwright'"
- Run: `playwright install`

### Issue: "Google Sheets API error"
- Verify `config/google_credentials.json` exists
- Verify service account has access to spreadsheet
- Check spreadsheet ID in config matches

### Issue: "Connection timeout"
- Check internet connection
- Verify firewall allows outbound connections
- Check tender portal websites are accessible

### Logs Location
```
./logs/app.log          # Main application log
./logs/app.log.1        # Rotated log files
```

---

## Support & Documentation

- **README.md** - Project overview
- **docs/TECHNICAL_SPEC.md** - Complete technical specification
- **docs/API_GUIDE.md** - API integration guide (create if needed)
- **docs/TROUBLESHOOTING.md** - Detailed troubleshooting (create if needed)

---

## Next Steps

1. ✅ Installation complete
2. 📧 Test email delivery (send test report)
3. 📊 Verify Google Sheets logging
4. 🧪 Run full pipeline end-to-end
5. 📅 Deploy scheduler
6. 📞 Set up monitoring/alerts

---

## Version Info

- **Project Version:** 1.0 MVP
- **Python:** 3.9+
- **Last Updated:** November 29, 2025
- **Maintainer:** Artion Medical

---

**Questions?** Contact the development team.
