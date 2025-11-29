# Project Deployment Checklist
# Artion Medical – Tender Intelligence System

## Pre-Deployment

- [ ] Python 3.9+ installed
- [ ] All dependencies installed: `pip install -r requirements.txt`
- [ ] Virtual environment configured and activated
- [ ] `.env` file created with all credentials
- [ ] `config.yml` reviewed and customized
- [ ] Hospital list updated with target hospitals
- [ ] OpenAI API key verified and working
- [ ] Google Sheets credentials downloaded and placed
- [ ] Email credentials configured (Gmail app password)
- [ ] KIMDIS/DIAVGEIA integration tested

## Development Testing

- [ ] Single scraper tested: `python main.py --run-once`
- [ ] Logs reviewed: `cat logs/app.log`
- [ ] Tenders collected and classified
- [ ] Database records created
- [ ] No errors in logs
- [ ] AI classification working with >80% accuracy
- [ ] Deduplication working correctly
- [ ] Email test sent successfully
- [ ] Google Sheets logging verified
- [ ] All unit tests passing: `pytest tests/ -v`

## Production Deployment

### Scheduling

- [ ] Windows Task Scheduler configured (if Windows)
  - [ ] Task 1: 07:00 execution
  - [ ] Task 2: 12:00 execution
  - [ ] Task 3: 16:00 execution
- [ ] OR cron jobs configured (if Linux/macOS)
- [ ] Test scheduler runs successfully

### Monitoring

- [ ] Log rotation configured
- [ ] Error alerting configured
- [ ] Backup procedures in place
- [ ] Data retention policy implemented
- [ ] Performance baseline established

### Documentation

- [ ] README.md updated with deployment info
- [ ] SETUP.md reviewed and verified
- [ ] API credentials documented securely
- [ ] Runbook created for troubleshooting
- [ ] Contact info for support added

## Post-Deployment

- [ ] First automated run completed successfully
- [ ] Report sent to stakeholders at 07:00
- [ ] Report sent at 12:00 verification
- [ ] Report sent at 16:00 verification
- [ ] Data appearing in Google Sheets
- [ ] No errors in logs after 7 days
- [ ] Performance metrics within targets
- [ ] Stakeholder feedback positive
- [ ] System handed over to operations team
- [ ] Support contact established

## Monitoring & Maintenance

### Weekly

- [ ] Check logs for errors
- [ ] Verify daily reports are being sent
- [ ] Check Google Sheets has current data
- [ ] Verify hospital data freshness

### Monthly

- [ ] Review system performance
- [ ] Check API rate limits and costs
- [ ] Update hospital list if needed
- [ ] Review AI classification accuracy
- [ ] Backup data files

### Quarterly

- [ ] Review and update documentation
- [ ] Optimize scraper performance
- [ ] Update AI categories if needed
- [ ] Stakeholder feedback session
- [ ] Plan improvements for next quarter

## Emergency Procedures

- [ ] Procedure to stop scheduler if needed
- [ ] Procedure to restart pipeline manually
- [ ] Rollback plan if deployment fails
- [ ] Data recovery procedures
- [ ] Escalation contacts identified

## Sign-Off

- [ ] Development Team Lead: _____________ Date: _______
- [ ] Operations Team: _________________ Date: _______
- [ ] Project Manager: _________________ Date: _______
- [ ] Stakeholder (Artion Medical): _____ Date: _______

---

**Deployment Date:** _______________
**System Status:** ☐ Active | ☐ Testing | ☐ Standby
**Next Review:** _______________
