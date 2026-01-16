# Architecture

**System design and component overview**

---

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────┐
│              Version Monitor POC                         │
└─────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
        ▼                   ▼                   ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│   Version    │   │   Locator    │   │   Report    │
│  Detection   │   │  Processing  │   │  Generation  │
└──────────────┘   └──────────────┘   └──────────────┘
        │                   │                   │
        │                   │                   │
        ▼                   ▼                   ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│   Android    │   │  E2E Tool    │   │   Jinja2     │
│     ADB      │   │  Locator      │   │  Templates   │
│              │   │   Files       │   │              │
└──────────────┘   └──────────────┘   └──────────────┘
```

---

## Component Details

### 1. Version Detection Module

**File:** `src/tools/version_utils.py`

**Responsibilities:**
- Get app version from Android device (via adb)
- Compare version strings (handle all formats)
- Manage version history (load/save JSON)

**Dependencies:**
- `subprocess` (for adb commands)
- `json` (for version history)
- `pathlib` (for file operations)

**Key Functions:**
- `get_app_version_from_device()` - Query device for version
- `compare_versions()` - Compare two versions
- `load_version_history()` - Load from JSON
- `save_version_history()` - Save to JSON

---

### 2. Locator Parser Module

**File:** `src/tools/locator_parser.py`

**Responsibilities:**
- Parse Python locator files from E2E-Automation-Tool
- Extract locator constants (ID, XPATH, etc.)
- Normalize locator format

**Dependencies:**
- `ast` (Python AST parser)
- `pathlib` (file operations)

**Key Functions:**
- `parse_locator_file()` - Parse single Python file
- `parse_all_locators()` - Parse all files for platform

**Input Format:**
```python
class AndroidHomePageLocators:
    WELCOME_TITLE = (AppiumBy.ID, "com.mcdonalds.app.qa:id/...")
```

**Output Format:**
```json
{
  "page_name": {
    "locator_name": {
      "type": "ID",
      "value": "com.mcdonalds.app.qa:id/..."
    }
  }
}
```

---

### 3. Locator Extractor Module

**File:** `src/tools/locator_extractor.py`

**Responsibilities:**
- Connect to Appium (using E2E-Automation-Tool config)
- Extract page source XML
- Parse XML and extract locators

**Dependencies:**
- `appium` (Appium Python client)
- `xml.etree.ElementTree` (XML parsing)
- E2E-Automation-Tool config files

**Key Functions:**
- `connect_to_appium()` - Create Appium driver
- `extract_locators_from_device()` - Extract from current page

---

### 4. Locator Comparator Module

**File:** `src/tools/locator_comparator.py`

**Responsibilities:**
- Compare device locators with file locators
- Identify changes (unchanged/changed/added/removed)
- Generate comparison statistics

**Dependencies:**
- None (pure logic)

**Key Functions:**
- `compare_locators()` - Main comparison logic
- `generate_comparison_stats()` - Calculate statistics

**Output:**
```json
{
  "unchanged": [...],
  "changed": [{"name": "...", "old": "...", "new": "..."}],
  "added": [...],
  "removed": [...],
  "stats": {
    "total": 100,
    "unchanged_count": 85,
    "changed_count": 10,
    "added_count": 3,
    "removed_count": 2
  }
}
```

---

### 5. Report Generator Module

**File:** `src/tools/report_generator.py`

**Responsibilities:**
- Generate HTML reports using Jinja2
- Format data for executive presentation
- Include charts and metrics

**Dependencies:**
- `jinja2` (template engine)
- `pathlib` (file operations)

**Key Functions:**
- `generate_html_report()` - Generate HTML from template
- `generate_console_report()` - Print to console

**Template:** `templates/report.html`

---

### 6. Main Script

**File:** `src/poc/version_monitor.py`

**Responsibilities:**
- Orchestrate entire workflow
- User interaction (version diff, approval)
- Error handling and logging

**Workflow:**
1. Detect version from device
2. Load version history
3. Compare → show diff
4. Request approval
5. If approved:
   - Extract locators
   - Parse locator files
   - Compare
   - Generate reports
   - Update history

---

## Data Flow

```
Device (Appium)
    │
    ▼
Version Detection
    │
    ▼
Version History (JSON)
    │
    ▼
Version Comparison
    │
    ├─→ Same Version → Exit
    │
    └─→ New Version → Show Diff → Approval
                        │
                        ├─→ Rejected → Exit
                        │
                        └─→ Approved → Extract Locators
                                          │
                                          ▼
                                    Parse Locator Files
                                          │
                                          ▼
                                    Compare Locators
                                          │
                                          ▼
                                    Generate Reports
                                          │
                                          ▼
                                    Update History
```

---

## File Structure

```
version-monitor-poc/
├── src/
│   ├── tools/
│   │   ├── version_utils.py       # Version detection
│   │   ├── locator_parser.py      # Parse Python files
│   │   ├── locator_extractor.py   # Extract from device
│   │   ├── locator_comparator.py  # Compare locators
│   │   └── report_generator.py   # Generate reports
│   └── poc/
│       └── version_monitor.py     # Main script
├── templates/
│   └── report.html                # Jinja2 template
├── data/
│   └── version_history.json        # Git-tracked history
└── reports/                        # Generated reports
```

---

## External Dependencies

### E2E-Automation-Tool
- **Path:** `../E2E-Automation-Tool` (configurable)
- **Used For:**
  - Locator files: `scenarios-dispatcher/locators/android/*.py`
  - Config: `scenarios-dispatcher/config/android_capabilities.json`
  - App package: `com.mcdonalds.app.qa`

### Appium
- **Connection:** `http://localhost:4723` (configurable)
- **Used For:** Device connection and page source extraction

---

## Error Handling

**Device Not Connected:**
- Check adb connection before version detection
- Clear error message with troubleshooting tips

**Appium Not Running:**
- Check Appium server status
- Provide instructions to start Appium

**Locator Files Not Found:**
- Validate E2E-Automation-Tool path
- List available locator files

**Version History Corrupted:**
- Backup existing file
- Create new history with current version

---

## Security Considerations

- ✅ No secrets in code (use .env)
- ✅ Validate all file paths
- ✅ Sanitize user inputs
- ✅ Git-track version history (audit trail)

---

**Last Updated:** January 2026
