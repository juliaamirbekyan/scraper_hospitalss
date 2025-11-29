# QUICK REFERENCE CARD
# Artion Medical – Tender Intelligence System

## 🚀 QUICK START (Copy & Paste)

```bash
# 1. Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1  # Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Setup environment
copy .env.example .env
# Edit .env with your API keys

# 4. Run once to test
python main.py --run-once

# 5. Start scheduler
python main.py --schedule
```

---

## 📁 KEY FILES

| File | Purpose | Edit? |
|------|---------|-------|
| `.env` | API keys (NEVER commit) | ✏️ YES |
| `config/config.yml` | Main settings | ✏️ YES |
| `config/hospitals.yml` | Hospital list | ✏️ YES |
| `main.py` | Entry point | ❌ Usually no |
| `src/` | Source code | ❌ Usually no |

---

## 🔑 REQUIRED API KEYS

1. **OpenAI** - `OPENAI_API_KEY`
   - Get: https://platform.openai.com/api-keys/
   - Cost: ~$0.01 per tender classification

2. **Google Sheets** (optional)
   - File: `config/google_credentials.json`
   - Get: Google Cloud Console → Service Account

3. **Gmail** (optional)
   - App Password for `EMAIL_PASSWORD`
   - Get: https://myaccount.google.com/apppasswords

---

## ⚙️ CONFIGURATION ESSENTIALS

### Report Times (config/config.yml)
```yaml
reporting:
  schedule:
    times: ["07:00", "12:00", "16:00"]
    timezone: "Europe/Athens"
```

### Hospital List (config/hospitals.yml)
```yaml
- id: 1
  name: "Hospital Name"
  procurement_url: "https://..."
```

---

## 📊 DATA LOCATIONS

| Data | Location |
|------|----------|
| Tenders | `data/tenders.json` |
| Contracts | `data/contracts.json` |
| Suppliers | `data/suppliers.json` |
| Logs | `logs/app.log` |

---

## 🧪 TESTING COMMANDS

```bash
# Run once
python main.py --run-once

# Check logs
tail -f logs/app.log

# Test scraper
python -c "from src.scrapers import TenderPortalScraper; print('OK')"

# Test AI
python -c "from src.ai import OpenAIClient; print('OK')"
```

---

## 🐛 TROUBLESHOOTING

| Issue | Solution |
|-------|----------|
| "API key not found" | Check `.env` file, verify `OPENAI_API_KEY` |
| "ModuleNotFoundError" | Run `pip install -r requirements.txt` |
| "Connection timeout" | Check internet, verify firewall |
| "No reports sent" | Check scheduler, verify `config.yml` times |
| "Email not delivered" | Verify SMTP credentials, check logs |

See SETUP.md for detailed troubleshooting.

---

## 📚 DOCUMENTATION MAP

```
Start → README.md
  ↓
Install → SETUP.md
  ↓
Deploy → DEPLOYMENT_CHECKLIST.md
  ↓
Learn → docs/TECHNICAL_SPEC.md
  ↓
Reference → PROJECT_INDEX.md
```

---

## 🎯 DEPLOYMENT OPTIONS

### Windows Task Scheduler
```
Program: C:\path\venv\Scripts\python.exe
Args: main.py --run-once
Trigger: Daily at 07:00, 12:00, 16:00
```

### Linux/macOS Cron
```bash
0 7,12,16 * * * cd /path/project && /path/venv/bin/python main.py --run-once
```

### Docker
```bash
docker build -t artion . 
docker run -d --name artion artion
```

---

## ✅ VERIFICATION CHECKLIST

```bash
# After installation, verify these work:
✓ python main.py --run-once  # Runs without error
✓ logs/app.log exists         # Logs are created
✓ data/tenders.json updated   # Data collected
✓ No critical errors in logs  # All good
```

---

## 🔒 SECURITY REMINDERS

⚠️ **NEVER commit these files:**
- `.env` - Contains API keys
- `config/google_credentials.json`
- `logs/` - May contain sensitive data

✅ **Always:**
- Use strong API key passwords
- Rotate credentials quarterly
- Monitor API usage
- Review logs for anomalies

---

## 📞 GET HELP

1. **Installation issues** → See SETUP.md
2. **Configuration questions** → See config/ files
3. **Technical details** → See docs/TECHNICAL_SPEC.md
4. **Architecture questions** → See README.md
5. **File reference** → See PROJECT_INDEX.md
6. **Deployment** → See DEPLOYMENT_CHECKLIST.md

---

## 📊 SYSTEM INFO

```
Python Required: 3.9+
Disk Space: ~500MB (with dependencies)
RAM Required: 512MB minimum
Network: Outbound HTTPS required

Update Check Command:
python --version

Environment Activation:
Windows: .\venv\Scripts\Activate.ps1
Linux/Mac: source venv/bin/activate
```

---

## 🎉 SUCCESS INDICATORS

Your system is working when:

✅ `python main.py --run-once` completes without errors
✅ `logs/app.log` shows "PIPELINE COMPLETE"
✅ `data/tenders.json` contains tenders
✅ Daily emails send at scheduled times
✅ No errors in logs for 24+ hours

---

## 📋 FIRST 24 HOURS CHECKLIST

- [ ] 1. Install dependencies
- [ ] 2. Configure .env
- [ ] 3. Run once: `python main.py --run-once`
- [ ] 4. Check logs for errors
- [ ] 5. Verify data collection
- [ ] 6. Deploy scheduler
- [ ] 7. Monitor for 24 hours
- [ ] 8. Check first automated report
- [ ] 9. Verify email delivery
- [ ] 10. Celebrate! 🎉

---

**Quick Reference Version: 1.0**  
**Last Updated: November 29, 2025**

For detailed information, see the corresponding documentation files.
