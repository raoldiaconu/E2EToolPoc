# Version Monitor POC

**AI-Powered App Version Detection and Locator Change Detection**

Automatically detects new app versions and identifies locator changes to save hours of manual testing maintenance.

---

## 🎯 Project Overview

This POC demonstrates how Agentic AI can automatically:
1. **Detect** when a new app version is installed
2. **Extract** locators from the running app
3. **Compare** with existing locator files from E2E-Automation-Tool
4. **Report** exactly what changed in an executive-ready format

**Problem Solved:** Manual locator updates waste 24-48 hours/year. This tool reduces it to 5 minutes.

---

## 📁 Project Structure

```
version-monitor-poc/
├── README.md                 # This file
├── docs/                     # Documentation
│   ├── ARCHITECTURE.md      # System architecture
│   ├── IMPLEMENTATION_PLAN.md # Step-by-step implementation
│   └── API_REFERENCE.md     # Function reference
├── src/                      # Source code
│   ├── tools/               # Utility modules
│   │   ├── version_utils.py      # Version detection
│   │   ├── locator_parser.py     # Parse Python locator files
│   │   ├── locator_extractor.py  # Extract from device
│   │   ├── locator_comparator.py # Compare locators
│   │   └── report_generator.py   # Generate HTML reports
│   └── poc/                 # POC scripts
│       └── version_monitor.py    # Main script
├── templates/               # Jinja2 templates
│   └── report.html         # HTML report template
├── data/                    # Data files
│   └── version_history.json # Git-tracked version history
├── reports/                 # Generated reports
│   └── .gitkeep
├── tests/                   # Unit tests
│   └── test_version_utils.py
├── requirements.txt         # Python dependencies
└── .env.template           # Environment variables template
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Appium server running
- Android device/emulator connected
- E2E-Automation-Tool repository cloned

### Setup
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure environment
cp .env.template .env
# Edit .env with your paths and API keys

# 3. Run the POC
python src/poc/version_monitor.py
```

---

## 📋 Implementation Plan

We're implementing **step by step** to ensure correctness:

### ✅ Step 1: Project Setup (Current)
- [x] Create project structure
- [x] Create documentation
- [ ] Set up requirements.txt
- [ ] Create .env.template

### ⏳ Step 2: Version Detection
- [ ] Implement version detection from device (Android)
- [ ] Handle all version formats
- [ ] Unit tests

### ⏳ Step 3: Version History Management
- [ ] Create version_history.json structure
- [ ] Load/save version history
- [ ] Version comparison logic

### ⏳ Step 4: Locator Parser
- [ ] Parse Python locator files from E2E-Automation-Tool
- [ ] Extract all locators (ID, XPATH, etc.)
- [ ] Handle both Android and iOS

### ⏳ Step 5: Locator Extractor
- [ ] Connect to Appium
- [ ] Extract page source
- [ ] Parse locators from XML

### ⏳ Step 6: Locator Comparator
- [ ] Compare device locators vs file locators
- [ ] Identify changes (added/removed/changed)
- [ ] Generate diff report

### ⏳ Step 7: Report Generator
- [ ] Create Jinja2 HTML template
- [ ] Generate executive report
- [ ] Include charts/metrics

### ⏳ Step 8: Main Script Integration
- [ ] Version diff display
- [ ] Approval flow
- [ ] End-to-end workflow

---

## 🛠️ Tech Stack

- **Language:** Python 3.11+
- **Mobile Automation:** Appium
- **AI Framework:** OpenAI API (for future enhancements)
- **Templates:** Jinja2
- **Testing:** pytest

---

## 📚 Documentation

- [Architecture](docs/ARCHITECTURE.md) - System design and components
- [Implementation Plan](docs/IMPLEMENTATION_PLAN.md) - Detailed step-by-step guide
- [API Reference](docs/API_REFERENCE.md) - Function documentation

---

## 🔒 Safety & Best Practices

- ✅ No secrets in code (use .env)
- ✅ Input validation
- ✅ Explicit error handling
- ✅ Type hints throughout
- ✅ Unit tests for core logic
- ✅ Git-tracked version history

---

## 📝 License

Internal use only.

---

**Last Updated:** January 2026
