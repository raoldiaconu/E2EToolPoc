# Implementation Plan

**Step-by-step guide for building the Version Monitor POC**

---

## Overview

We're building this **incrementally** to ensure correctness and maintainability. Each step is small, testable, and documented.

---

## Step 1: Project Setup ✅

**Goal:** Create project structure and basic configuration

**Tasks:**
- [x] Create project folder structure
- [x] Create README.md
- [ ] Create requirements.txt with dependencies
- [ ] Create .env.template
- [ ] Initialize git repository

**Files Created:**
- `README.md`
- `docs/IMPLEMENTATION_PLAN.md`
- `docs/ARCHITECTURE.md` (next)

**Verification:**
```bash
# Check structure
tree version-monitor-poc

# Verify Python version
python --version  # Should be 3.11+
```

---

## Step 2: Version Detection

**Goal:** Detect app version from connected Android device

**Tasks:**
- [ ] Create `src/tools/version_utils.py`
- [ ] Implement `get_app_version_from_device()` using adb
- [ ] Handle all version formats (semantic, custom, etc.)
- [ ] Add error handling for device not connected
- [ ] Write unit tests

**Key Functions:**
```python
def get_app_version_from_device(platform: str, package_name: str) -> Optional[str]:
    """Get app version from device using adb"""
    pass

def compare_versions(current: str, previous: Optional[str]) -> Dict[str, Any]:
    """Compare two version strings"""
    pass
```

**Test Cases:**
- Valid version detection
- Device not connected
- Package not found
- Different version formats

**Verification:**
```bash
# Run tests
pytest tests/test_version_utils.py -v

# Manual test
python -c "from src.tools.version_utils import get_app_version_from_device; print(get_app_version_from_device('android', 'com.mcdonalds.app.qa'))"
```

---

## Step 3: Version History Management

**Goal:** Track version history in git-tracked JSON file

**Tasks:**
- [ ] Create `data/version_history.json` structure
- [ ] Implement `load_version_history()`
- [ ] Implement `save_version_history()`
- [ ] Implement `add_version_to_history()`
- [ ] Handle first run (no history file)
- [ ] Write unit tests

**JSON Structure:**
```json
{
  "last_known_version": "25.114.US.4426",
  "versions": [
    {
      "version": "25.114.US.4426",
      "detected_at": "2026-01-15T10:30:00",
      "metadata": {}
    }
  ],
  "created_at": "2026-01-15T10:00:00",
  "updated_at": "2026-01-15T10:30:00"
}
```

**Verification:**
```bash
# Test load/save
pytest tests/test_version_history.py -v

# Check git tracking
git status data/version_history.json
```

---

## Step 4: Locator Parser

**Goal:** Parse Python locator files from E2E-Automation-Tool

**Tasks:**
- [ ] Create `src/tools/locator_parser.py`
- [ ] Use AST to parse Python files
- [ ] Extract class attributes (locator constants)
- [ ] Handle both Android and iOS locator files
- [ ] Support all locator types (ID, XPATH, ACCESSIBILITY_ID, etc.)
- [ ] Write unit tests

**Key Functions:**
```python
def parse_locator_file(file_path: Path) -> Dict[str, Tuple[str, str]]:
    """Parse a Python locator file and return dict of {name: (type, value)}"""
    pass

def parse_all_locators(e2e_tool_path: Path, platform: str) -> Dict[str, Dict]:
    """Parse all locator files for a platform"""
    pass
```

**Example Input (home_page_locators.py):**
```python
class AndroidHomePageLocators:
    WELCOME_TITLE = (AppiumBy.ID, "com.mcdonalds.app.qa:id/...")
    MORE_BUTTON = (AppiumBy.XPATH, '//android.widget.TextView[@text="More"]')
```

**Example Output:**
```json
{
  "home": {
    "WELCOME_TITLE": {"type": "ID", "value": "com.mcdonalds.app.qa:id/..."},
    "MORE_BUTTON": {"type": "XPATH", "value": "//android.widget.TextView[@text=\"More\"]"}
  }
}
```

**Verification:**
```bash
# Test parser
pytest tests/test_locator_parser.py -v

# Manual test
python -c "from src.tools.locator_parser import parse_all_locators; import json; print(json.dumps(parse_all_locators(Path('../E2E-Automation-Tool/scenarios-dispatcher/locators'), 'android'), indent=2))"
```

---

## Step 5: Locator Extractor

**Goal:** Extract locators from running app via Appium

**Tasks:**
- [ ] Create `src/tools/locator_extractor.py`
- [ ] Connect to Appium using E2E-Automation-Tool config
- [ ] Get page source XML
- [ ] Parse XML and extract all locators
- [ ] Filter and normalize locators
- [ ] Write unit tests (with mock Appium)

**Key Functions:**
```python
def connect_to_appium(platform: str, config_path: Path) -> webdriver.Remote:
    """Connect to Appium using E2E-Automation-Tool config"""
    pass

def extract_locators_from_device(driver: webdriver.Remote, page_name: str) -> List[Dict]:
    """Extract locators from current page"""
    pass
```

**Verification:**
```bash
# Test with mock
pytest tests/test_locator_extractor.py -v

# Manual test (requires Appium running)
python -c "from src.tools.locator_extractor import extract_locators_from_device; ..."
```

---

## Step 6: Locator Comparator

**Goal:** Compare device locators with file locators and find changes

**Tasks:**
- [ ] Create `src/tools/locator_comparator.py`
- [ ] Implement comparison logic
- [ ] Identify: unchanged, changed, added, removed
- [ ] Generate diff report
- [ ] Write unit tests

**Key Functions:**
```python
def compare_locators(file_locators: Dict, device_locators: List[Dict]) -> Dict[str, Any]:
    """Compare file locators with device locators"""
    pass
```

**Output Structure:**
```json
{
  "unchanged": [...],
  "changed": [{"name": "...", "old": "...", "new": "..."}],
  "added": [...],
  "removed": [...],
  "stats": {...}
}
```

**Verification:**
```bash
pytest tests/test_locator_comparator.py -v
```

---

## Step 7: Report Generator

**Goal:** Generate executive-ready HTML reports using Jinja2

**Tasks:**
- [ ] Create `templates/report.html` (Jinja2 template)
- [ ] Create `src/tools/report_generator.py`
- [ ] Design report layout (executive-friendly)
- [ ] Include charts/metrics
- [ ] Generate both console and HTML output
- [ ] Write unit tests

**Key Functions:**
```python
def generate_html_report(comparison_results: Dict, output_path: Path) -> Path:
    """Generate HTML report from comparison results"""
    pass
```

**Report Sections:**
- Executive Summary
- Version Change Info
- Locator Change Statistics
- Detailed Change List
- Action Items

**Verification:**
```bash
# Test report generation
pytest tests/test_report_generator.py -v

# Open generated report
open reports/version_report_*.html
```

---

## Step 8: Main Script Integration

**Goal:** Integrate all components into main script

**Tasks:**
- [ ] Create `src/poc/version_monitor.py`
- [ ] Implement version detection flow
- [ ] Show version diff to user
- [ ] Implement approval flow
- [ ] Run extraction → comparison → reporting
- [ ] Update version history
- [ ] Error handling and logging

**Workflow:**
1. Get current version from device
2. Load version history
3. Compare versions → show diff
4. If new version → ask approval
5. If approved:
   - Extract locators from device
   - Parse locator files
   - Compare
   - Generate reports
   - Update history

**Verification:**
```bash
# Run end-to-end
python src/poc/version_monitor.py

# Check outputs
ls -la reports/
cat data/version_history.json
```

---

## Testing Strategy

**Unit Tests:**
- Each module has corresponding test file
- Mock external dependencies (Appium, file system)
- Test edge cases and error conditions

**Integration Tests:**
- Test full workflow with mock data
- Test with real Appium (optional, requires setup)

**Manual Testing:**
- Run script with real device
- Verify reports are accurate
- Check version history updates

---

## Next Steps After POC

1. Expand to all pages (not just home page)
2. Add AI-powered locator suggestions
3. Auto-update locator files (with approval)
4. Schedule automatic checks
5. Integrate with CI/CD

---

**Status:** Step 1 in progress
