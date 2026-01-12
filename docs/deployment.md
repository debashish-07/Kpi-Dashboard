# Deployment Guide

## Production Checklist

### Pre-Deployment (1-2 hours)

- [ ] **Data Validation**
  - [ ] `data/work_orders.csv` present and valid (required columns: id, creation_date, status, assigned_to)
  - [ ] `data/deliveries.csv` present and valid (required columns: work_order_id, delivery_date, actual_delivery_date)
  - [ ] CSV encoding is UTF-8
  - [ ] No missing critical columns

- [ ] **Configuration Review**
  - [ ] `config/kpi_config.json` — KPI targets match business requirements
  - [ ] `config/decision_tables/` — All lookup tables configured
  - [ ] AI budget set appropriately (start with $100/month)
  - [ ] GEMINI_API_KEY set in environment

- [ ] **Backend Verification**
  - [ ] `backend_api.py` imports without errors
  - [ ] All required Python packages installed (requirements.txt)
  - [ ] Port 5000 available (not blocked by firewall)
  - [ ] Logging directory `/reports/` writable

- [ ] **Frontend Verification**
  - [ ] `npm install` completed (249 packages)
  - [ ] No TypeScript/Lint errors
  - [ ] `vite.config.js` configured for target environment
  - [ ] Public assets in `/public` accessible

- [ ] **Security**
  - [ ] API_KEY not in version control
  - [ ] CORS origins configured for production domain
  - [ ] Rate limiting enabled (50 AI req/hour)
  - [ ] Role-based access control verified

### Startup (5 minutes)

**Windows Batch Script:**
```pwsh
# In PowerShell, from project root:
.\start_all.bat
```

**Manual Startup:**

Terminal 1 - Backend:
```pwsh
# Activate venv
.\.venv\Scripts\activate

# Start Flask
python backend_api.py
```

Terminal 2 - Frontend:
```pwsh
# Install if needed
npm install

# Start Vite (with network access)
npm run dev:host
```

### Verification (5 minutes)

1. **Backend Health Check**
   ```bash
   curl http://localhost:5000/api/health
   # Expected: {"status": "ok"}
   ```

2. **Frontend Access**
   - Open http://localhost:5173
   - Should see Dashboard with server status badge
   - Badge should show "Server: Online" in green

3. **KPI Calculation**
   - Click any KPI card
   - Data should load from `/api/kpi/calculate`
   - Quarterly values visible

4. **Assistant Test**
   - Navigate to "Team Chat / AI"
   - Click "Why is OTD below target?" suggestion
   - Should see instant rule-based response
   - Action buttons should be clickable

5. **Integration Test**
   ```pwsh
   .\.venv\Scripts\python.exe testing_integration.py
   ```
   - Should complete in <2 minutes
   - All tests should pass
   - Check `/reports/test_logs/` for details

## Environment Variables

### Required

```
GEMINI_API_KEY=your_gemini_api_key_here
```

### Optional

```
# Flask
FLASK_ENV=production
FLASK_DEBUG=0

# Frontend
VITE_API_URL=http://localhost:5000
VITE_API_TIMEOUT=30000

# AI
AI_PROVIDER=gemini  # or 'mock' for testing
AI_BUDGET_MONTHLY=100
AI_RATE_LIMIT=50  # requests per hour
```

## Running Tests

### Integration Test Suite
```pwsh
.\.venv\Scripts\python.exe testing_integration.py
```

Checks:
- Backend startup and health
- Data loading (work_orders, deliveries)
- KPI calculations
- AI cost tracking
- API response times
- Cache functionality

### Manual Smoke Test
```pwsh
# Test backend endpoints
curl http://localhost:5000/api/health
curl http://localhost:5000/api/data/work-orders
curl http://localhost:5000/api/kpi/calculate

# Test frontend loads
curl http://localhost:5173
```

## Logs & Monitoring

### Log Locations

| Log Type | Location | Contents |
|----------|----------|----------|
| **API Logs** | `/reports/` (stdout) | Request/response logs |
| **AI Cost** | `/reports/ai_cost_logs/` | Gemini API usage |
| **Test Results** | `/reports/test_logs/` | Integration test output |
| **Cache Stats** | `/reports/cache_stats/` | Hit rate, TTL info |

### Monitoring Checklist

**Daily:**
- [ ] Check AI cost logs (`/reports/ai_cost_logs/`)
- [ ] Verify budget status (should be <50% spent)
- [ ] Check error logs for exceptions

**Weekly:**
- [ ] Review KPI accuracy (sample calculations)
- [ ] Audit data quality (check for missing values)
- [ ] Test PDF export functionality

**Monthly:**
- [ ] Generate AI cost report
- [ ] Review cache hit rates
- [ ] Update KPI targets if needed
- [ ] Backup data files

## Troubleshooting

### Port Already in Use

**Error:** `Address already in use`

**Solution:**
```pwsh
# Find process on port 5000
netstat -ano | findstr :5000

# Kill process (replace PID with actual number)
taskkill /PID 12345 /F
```

### Backend Won't Connect

**Error:** Frontend shows "Server: Offline"

**Checks:**
1. Backend running? `python backend_api.py`
2. Port 5000 accessible? `curl http://localhost:5000/api/health`
3. CORS configured? Check `ALLOWED_ORIGINS` in `backend_api.py`
4. Firewall blocking? Check Windows Defender or antivirus

### CSV Not Found

**Error:** `FileNotFoundError: data/work_orders.csv`

**Solution:**
1. Check files exist: `ls data/`
2. Check working directory: Backend should run from project root
3. Check file encoding: Must be UTF-8

### High AI Costs

**Symptom:** Budget depleting faster than expected

**Investigation:**
1. Check `/reports/ai_cost_logs/gemini_usage.json`
2. Look for patterns: Which queries trigger AI?
3. Options:
   - Add more rule patterns in `assistantService.js`
   - Lower `AI_BUDGET_MONTHLY` to trigger alerts earlier
   - Enable aggressive caching

### Slow PDF Export

**Symptom:** "Download Quarterly Report" takes >10 seconds

**Optimization:**
1. Reduce report content (fewer tables/charts)
2. Enable report caching: `ReportCache` in `backend_api.py`
3. Use simplified PDF format (fewer pages)

## Production Deployment Steps

### Step 1: Prepare Server
```bash
# Install Python 3.11+ and Node.js 20+
python --version
node --version

# Clone repo and install
git clone ...
cd kpi-work-order
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
npm install
```

### Step 2: Configure Environment
```bash
# Create .env file
echo "GEMINI_API_KEY=your_key" > .env

# Update config for production
# Edit config/kpi_config.json with real KPI targets
```

### Step 3: Verify Data
```bash
# Check data files
python -c "import pandas as pd; print(len(pd.read_csv('data/work_orders.csv')))"
python -c "import pandas as pd; print(len(pd.read_csv('data/deliveries.csv')))"
```

### Step 4: Run Tests
```bash
python testing_integration.py
npm run build  # Check for build errors
```

### Step 5: Start Servers
```bash
# Backend (keep running)
python backend_api.py

# Frontend (build for production)
npm run build
npm run preview  # Or use web server (nginx, Apache)
```

### Step 6: Monitor
```bash
# Check logs
tail -f reports/ai_cost_logs/*
tail -f reports/test_logs/*

# Periodic health check
curl http://localhost:5000/api/health/system
```

## Rollback Procedure

If issues arise after deployment:

1. **Stop servers** — Ctrl+C on both terminals
2. **Check logs** — Review `/reports/` for error messages
3. **Revert config** — Restore previous `config/kpi_config.json`
4. **Revert data** — Use backup from `data/*_backup.csv`
5. **Restart** — Run `start_all.bat` again

## Support & Escalation

### Tier 1: Self-Help
- Check [SYSTEM_OVERVIEW.md](SYSTEM_OVERVIEW.md) — Understand components
- Review logs in `/reports/`
- Run integration tests

### Tier 2: Debugging
- Check [ARCHITECTURE.md](ARCHITECTURE.md) — Data flow and API design
- Inspect `/config/kpi_config.json` — KPI definitions
- Trace request in browser DevTools

### Tier 3: Expert Support
- Review `/src/` and `backend_api.py` source code
- Check git log for recent changes
- Enable debug mode in Flask (`FLASK_DEBUG=1`)

---

Last updated: January 12, 2026

### Performance
- [ ] Delta processing tested
- [ ] Cache invalidation verified
- [ ] AI budget configured
- [ ] Response time < 2 seconds for all endpoints

### Security
- [ ] API authentication enabled
- [ ] Sensitive data not in logs
- [ ] CORS configured for production
- [ ] Input validation on all endpoints

## Deployment Steps

### 1. Backend Setup
```bash
# Create virtual environment
python -m venv .venv
.\.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Test locally
pytest tests/ -v
python backend_api.py  # Should start on port 5000
```

### 2. Frontend Setup
```bash
# Install dependencies
npm install

# Build for production
npm run build  # Creates dist/ folder

# Test build
npm run preview  # Should serve on port 4173
```

### 3. Verify API Connectivity
```bash
# From frontend terminal
curl http://localhost:5000/api/health
# Expected: {"status": "healthy", "timestamp": "2026-01-09T..."}
```

### 4. Run Full System Test
```bash
python testing_integration.py
# Check reports/test_logs/ for results
```

### 5. Production Deployment
```bash
# On production server
./deploy.sh  # Windows: deploy.bat

# Or manual deployment
python backend_api.py &  # Background
npm run dev  # Or serve dist/ with nginx
```

## Monitoring After Deployment

### Daily Health Checks
1. Dashboard loads
2. KPI calculations complete < 2 seconds
3. No errors in logs
4. AI budget < 50% used

### Weekly Review
1. Data quality metrics
2. Performance trends
3. User feedback
4. Escalated alerts

### Monthly Analysis
1. KPI trend review
2. Confidence score analysis
3. System optimization opportunities
4. Planned maintenance

## Rollback Procedure

If deployment fails:

```bash
# 1. Revert code
git revert <commit-hash>

# 2. Restore data backup
cp data/backup/work_orders.csv data/work_orders.csv
cp data/backup/deliveries.csv data/deliveries.csv

# 3. Restart services
python backend_api.py &
npm run dev

# 4. Verify health
curl http://localhost:5000/api/health
```

## Production Configuration

### Environment Variables
```
FLASK_ENV=production
DEBUG=False
AI_BUDGET_MONTHLY=1000
AI_BUDGET_DAILY=50
CACHE_TTL=3600
```

### Logging Configuration
```
- Log level: INFO (production), DEBUG (staging)
- Output: File + Console
- Rotation: Daily at midnight
- Retention: 30 days
```

### Performance Tuning
```
- Worker processes: 4
- Cache size: 1GB
- Delta sync interval: 5 minutes
- Report cache TTL: 1 hour
```

## Post-Deployment Validation

✅ All APIs respond within SLA
✅ KPI calculations match expected values
✅ Reports export correctly
✅ No data loss
✅ User permissions working
✅ Admin functions accessible
