# Duplicate Data Checker - MVP Specification

## MVP Philosophy
**Build the fastest path to value**: A single-page application that takes a file, detects duplicates, and delivers actionable insights with real examples in under 60 seconds.

**Core Value Proposition**: Users upload data and immediately understand not just *how many* duplicates exist, but *why* they exist and *what to do about it*.

---

## MVP Scope: What's In

### 1. File Input (Simple & Fast)
**Formats Supported**:
- CSV files (.csv)
- Excel files (.xlsx) - single sheet only (active/first sheet)

**Implementation**:
- Streamlit `file_uploader` widget
- Auto-detect CSV delimiter (comma, tab, semicolon)
- UTF-8 encoding with fallback to Latin-1
- Max file size: 50MB (configurable)
- No drag-drop needed (Streamlit handles it)

**Validation**:
- Check file is not empty
- Verify at least 2 rows (header + data)
- Display error message if parsing fails

### 2. Data Preview (Quick Sanity Check)
**Display**:
- First 10 rows in a table
- Column names as headers
- Total row count
- Column count

**Purpose**: Let user confirm file loaded correctly before proceeding

### 3. Column Selection (Simple Checkbox Interface)
**Options**:
- List all columns with checkboxes
- "Select All" button (default: all selected)
- "Clear All" button

**Interaction**:
- At least 1 column must be selected
- Show count of selected columns
- Display message: "Duplicates will be checked across [N] selected columns"

**No complexity**: No column reordering, no presets, no grouping

### 4. Detection Options (2 Toggles Only)
Keep it minimal but address most common issues:

1. **Ignore case** (default: ON)
   - "JOHN DOE" = "john doe"

2. **Trim whitespace** (default: ON)
   - " email@test.com " = "email@test.com"

**That's it.** No fuzzy matching, no complex rules.

### 5. Duplicate Detection (Fast & Accurate)

**Process**:
1. Apply transformations (case, whitespace) to selected columns
2. Use pandas `duplicated()` for detection
3. Group duplicates using hash-based grouping
4. Mark first occurrence as "original", rest as "duplicates"

**Performance Target**: < 5 seconds for 100K rows

### 6. Core Statistics (Essential Metrics Only)

Display in a clean, scannable format:

```
📊 DUPLICATE ANALYSIS RESULTS

Total Rows: 10,450
Unique Rows: 8,230 (78.8%)
Duplicate Rows: 2,220 (21.2%)
Duplicate Groups: 892

Redundancy: 1,328 excess copies (12.7% waste)

⏰ Timestamp Columns Detected: 2 (created_at, updated_at)
```

**Definitions displayed on hover/info icon**:
- **Unique Rows**: Records that appear only once
- **Duplicate Rows**: Records that have copies
- **Duplicate Groups**: Number of distinct duplicate sets
- **Redundancy**: Total duplicates minus one original per group
- **Timestamp Columns Detected**: Date/time columns found for temporal analysis

### 7. Pattern Analysis (4 Core Patterns)

Focus on the most common and valuable patterns that reveal root causes:

#### Pattern 1: Exact Duplicates
**What**: Identical records across all selected columns

**Insight Generation**:
- Count and percentage
- Show 2 example groups (3-5 rows each)
- Simple explanation: "These rows are completely identical. Likely caused by: accidental re-import, double-submission, or system error."

#### Pattern 2: Near-Duplicates (Formatting Issues)
**What**: Records that differ only by case or whitespace

**Detection**: Compare with and without transformations
- If duplicates increase when case/whitespace ignored → formatting issue

**Insight Generation**:
- Count how many additional duplicates found with normalization
- Show 2-3 examples side-by-side:
  ```
  Row 45:  "John Doe" | "john.doe@email.com"
  Row 203: "john doe" | " john.doe@email.com"
  ```
- Explanation: "Data entry inconsistency. Fix: Add input validation and auto-trimming."

#### Pattern 3: Partial Duplicates (Subset Column Matching)
**What**: Records duplicate on subset of selected columns

**Detection**:
- If user selected 4+ columns, check duplicates on each column individually
- Find columns with higher duplication rates

**Insight Generation**:
- Identify which single columns have most duplicates
- Show example where column X matches but other columns differ:
  ```
  Rows 12, 45, 89 share same email: "admin@company.com"
  But have different names: "John Admin", "Jane Admin", "Admin User"

  → Possible shared account or test data
  ```
- Explanation: "Multiple entries share key identifiers. Check if this is a shared account, test data, or business rule issue."

#### Pattern 4: Temporal Patterns (Timestamp Analysis)
**What**: Analyze when duplicates were created relative to each other

**Automatic Timestamp Detection**:
- Scan all columns (not just selected ones) for timestamp/date data
- Detect even if stored as strings (parse common formats)
- Look for column names: `created_at`, `updated_at`, `timestamp`, `date`, `datetime`, `time`, `created`, `modified`, `inserted_at`
- Parse formats automatically:
  - ISO 8601: `2024-01-15T14:30:00Z`
  - US dates: `01/15/2024 2:30 PM`
  - European: `15-01-2024 14:30`
  - Unix timestamps: `1705329000`
  - Date only: `2024-01-15`

**Temporal Analysis**:
For each timestamp column found, analyze duplicate groups:

1. **Calculate time gaps** between duplicate records within each group
2. **Categorize temporal patterns**:
   - **Immediate** (< 1 second): Form double-submission, API race condition
   - **Quick** (1-60 seconds): User clicking twice, retry logic
   - **Same minute** (< 5 minutes): Batch processing overlap
   - **Same hour** (< 60 minutes): Scheduled job running multiple times
   - **Same day**: Daily job errors or manual re-entry
   - **Regular intervals** (e.g., every 24 hours, every hour): Scheduled job bugs
   - **Scattered** (random intervals): Different root cause, manual errors

3. **Quantify patterns** per timestamp column:
   - Percentage of duplicates in each temporal category
   - Average time gap between duplicates
   - Most common time gap (mode)
   - Min/max time gaps

**Insight Generation**:
For each timestamp column, show:

```
⏰ TIMESTAMP ANALYSIS: created_at

Temporal Pattern Distribution:
- Immediate duplicates (< 1s): 456 rows (45.2%)
- Quick duplicates (1-60s): 234 rows (23.1%)
- Same day: 178 rows (17.6%)
- Scattered: 142 rows (14.1%)

Key Finding: 45% of duplicates created within 1 second

Examples - Immediate Duplicates (< 1 second apart):
┌──────┬─────────────┬─────────────────────┬───────────┐
│ Row  │ customer_id │ created_at          │ Time Gap  │
├──────┼─────────────┼─────────────────────┼───────────┤
│ 1205 │ CUST-5521   │ 2024-01-15 14:30:22 │ original  │
│ 1206 │ CUST-5521   │ 2024-01-15 14:30:22 │ 0.3 sec   │
│ 1207 │ CUST-5521   │ 2024-01-15 14:30:23 │ 1.0 sec   │
└──────┴─────────────┴─────────────────────┴───────────┘

Root Cause Hypothesis:
Duplicates created within milliseconds suggest API endpoint being
called multiple times (double-click submission) or race condition
in concurrent processing.

Examples - Regular Interval Pattern:
Group 1: Records at 2024-01-15 09:00, 2024-01-16 09:00, 2024-01-17 09:00
Group 2: Records at 2024-01-15 10:00, 2024-01-16 10:00, 2024-01-17 10:00
→ Exactly 24 hours apart = Daily scheduled job running incorrectly

Recommendation:
- For immediate duplicates: Add request deduplication/idempotency keys
- For regular intervals: Check scheduled job logic (cron/scheduler)
- For same-day patterns: Review daily batch processes
```

**Multi-Timestamp Support**:
If multiple timestamp columns exist (e.g., `created_at` and `updated_at`):
- Analyze each independently
- Compare patterns across timestamps
- Identify if duplicates created together vs. updated at different times

Example insight:
```
📊 Cross-timestamp insight:
Duplicates have identical created_at (same second) but different
updated_at values → Records duplicated at creation, then modified
separately. Suggests form submission issue, not database sync issue.
```

**Performance Note**:
- Timestamp parsing and analysis adds ~1-2 seconds max
- Only analyze timestamp columns (not all columns)
- Use vectorized pandas datetime operations

**Why This Pattern is Critical**:
- Temporal patterns reveal *when* and *how* duplicates are introduced
- Immediate duplicates = different root cause than daily duplicates
- Actionable: Points to specific system components (API, scheduler, batch job)
- Often the smoking gun that explains everything

### 8. Duplicate Data View (Interactive Table)

**Features**:
- Sortable, filterable table showing all duplicate groups
- Group ID column to identify which records belong together
- First row of each group highlighted (the "original")
- Expandable groups (click to see all members)
- Search within duplicates

**Limit**: Show first 1000 duplicate rows max (with note if more exist)

### 9. Export (2 Essential Formats)

#### Export 1: Summary Report (CSV)
Simple CSV file with:
- Statistics section
- Pattern summary
- List of duplicate groups with row numbers

#### Export 2: Duplicate Records (CSV)
All duplicate rows with additional columns:
- `duplicate_group_id`: Which group this belongs to
- `is_original`: TRUE/FALSE (first occurrence marked TRUE)
- `duplicate_count`: How many copies in this group
- `time_gap_seconds`: If timestamp column exists, seconds since first occurrence in group

**No PDFs, no Excel workbooks, no fancy reports.** Just data.

---

## MVP User Flow

```
┌─────────────────────────────────────────────────┐
│ 1. UPLOAD FILE                                  │
│    [Browse/Drag CSV or Excel]                   │
└────────────────┬────────────────────────────────┘
                 │
                 ↓
┌─────────────────────────────────────────────────┐
│ 2. PREVIEW DATA                                 │
│    ✓ 10,450 rows loaded                        │
│    ✓ 12 columns detected                       │
│    [Show first 10 rows]                        │
└────────────────┬────────────────────────────────┘
                 │
                 ↓
┌─────────────────────────────────────────────────┐
│ 3. SELECT COLUMNS                               │
│    ☑ email                                     │
│    ☑ phone_number                              │
│    ☑ customer_id                               │
│    [Select All] [Clear All]                    │
│                                                 │
│    Options:                                     │
│    ☑ Ignore case    ☑ Trim whitespace         │
└────────────────┬────────────────────────────────┘
                 │
                 ↓
┌─────────────────────────────────────────────────┐
│ 4. [ANALYZE DUPLICATES] ← Single button        │
└────────────────┬────────────────────────────────┘
                 │
                 ↓ (2-5 seconds)
┌─────────────────────────────────────────────────┐
│ 5. RESULTS DASHBOARD                            │
│                                                 │
│    📊 Statistics (card at top)                 │
│    ⏰ Timestamp columns detected               │
│    📈 Simple bar chart (optional)              │
│    🔍 4 Pattern Analyses with examples         │
│         - Exact duplicates                      │
│         - Near-duplicates (formatting)          │
│         - Partial duplicates (subset)           │
│         - Temporal patterns (timestamps)        │
│    📋 Duplicate data table                     │
│    💾 Export buttons                           │
└─────────────────────────────────────────────────┘
```

**Total clicks to insight: 3** (upload, select columns, analyze)

---

## Technical Stack (MVP)

### Core Technologies
- **Python 3.9+**
- **Streamlit 1.28+**: Entire UI
- **pandas 2.0+**: All data processing (includes datetime parsing)
- **openpyxl**: Excel reading
- **python-dateutil**: Flexible timestamp parsing for various formats

### Optional Dependencies
- **plotly**: Simple bar chart (duplicate group size distribution)
- **chardet**: Encoding detection (fallback)

**No database, no authentication, no API, no complex frontend framework.**

### File Structure
```
dupes_chk/
├── app.py                      # Main Streamlit application
├── requirements.txt            # Python dependencies
├── utils/
│   ├── file_handler.py        # File upload and parsing
│   ├── duplicate_detector.py  # Core detection logic
│   ├── pattern_analyzer.py    # Pattern detection (3 patterns)
│   └── timestamp_analyzer.py  # Temporal pattern analysis
└── README.md                  # Setup instructions
```

**Total files to write: ~6** (including docs)

---

## Development Timeline

### Week 1: Core Functionality
- **Day 1-2**: File upload, parsing, preview
- **Day 3-4**: Column selection, duplicate detection
- **Day 5**: Basic statistics display

### Week 2: Insights & Polish
- **Day 1-2**: 3 pattern analyzers (exact, near, partial)
- **Day 3**: Timestamp detection and temporal pattern analysis
- **Day 4**: Duplicate data table view
- **Day 5**: Export functionality

### Week 3: Polish & Testing
- **Day 1-2**: UI polish, error handling
- **Day 3**: Testing with various datasets
- **Day 4-5**: Bug fixes, performance optimization

**Total: 12 days to working MVP**

---

## What's NOT in MVP (Save for V2)

### Excluded Features
❌ Fuzzy matching / similarity scores
❌ AI-generated insights (use rule-based logic)
❌ Multiple file comparison
❌ Save/load analysis history
❌ User accounts or authentication
❌ Multi-sheet Excel support
❌ Database connections
❌ Custom pattern creation
❌ Scheduling/automation
❌ Advanced visualizations (heatmaps, timelines)
❌ PDF reports
❌ Collaborative features
❌ API access
❌ Partial file preview (just load entire file)
❌ Progress bars (if < 5 sec, not needed)

### Why Excluded?
- **Speed**: Each adds complexity and dev time
- **Focus**: Core value is pattern detection with examples
- **Iteration**: Get MVP in users' hands, then enhance based on feedback

---

## Performance Requirements

| Metric | Target | Rationale |
|--------|--------|-----------|
| File upload & parse | < 2 sec | Immediate feedback |
| Duplicate detection (50K rows) | < 3 sec | No coffee break needed |
| Pattern analysis (3 patterns) | < 2 sec | Fast insight generation |
| Timestamp analysis | < 2 sec | Vectorized datetime operations |
| Total time to results | < 12 sec | Stay in flow state |
| UI responsiveness | Instant | Streamlit native |

**Dataset Size Targets**:
- Comfortable: Up to 100K rows
- Acceptable: Up to 500K rows (with warning)
- Not supported: > 1M rows (show error, suggest sampling)

---

## Success Metrics (MVP)

### Functional Success
✅ User can upload file and see results in < 30 sec
✅ All 4 patterns detected correctly on test datasets
✅ Timestamp columns auto-detected with 90%+ accuracy
✅ Temporal patterns quantified with specific time gaps
✅ Examples shown are actual data from user's file
✅ Export produces usable CSV files
✅ No crashes on valid CSV/Excel files < 50MB

### User Value
✅ User understands why duplicates exist (not just that they exist)
✅ User can take action based on insights
✅ User saves time vs. manual inspection in Excel

### Technical Success
✅ Runs on local machine (no deployment complexity)
✅ Installs with `pip install -r requirements.txt`
✅ Launches with `streamlit run app.py`
✅ Works on Windows, Mac, Linux

---

## MVP Demo Script

**Scenario**: E-commerce customer database with 15,000 rows

1. **Upload**: Drag `customers.csv` → Loads in 1 second
2. **Preview**: See 15,000 rows, 8 columns detected (includes created_at timestamp)
3. **Select**: Choose `email`, `phone`, `customer_id` columns
4. **Analyze**: Click button → Results in 4 seconds
5. **Results**:
   ```
   📊 21.5% duplicates found (3,225 rows)
   ⏰ 1 timestamp column detected: created_at

   Pattern 1: 1,200 exact duplicates (likely re-imports)
   Example: Order processed twice on 2024-01-15

   Pattern 2: 890 formatting issues
   Example: "john@email.com" vs " john@email.com "

   Pattern 3: 450 shared email addresses
   Example: "info@company.com" used by 8 different names
   → Shared corporate email

   Pattern 4: Temporal Analysis (created_at)
   - 1,456 duplicates created within 1 second (45.2%)
   - 678 duplicates created same day (21.0%)

   Example: Customer CUST-5521 recorded 3 times:
   - 2024-01-15 14:30:22.341 (original)
   - 2024-01-15 14:30:22.698 (0.4 sec later)
   - 2024-01-15 14:30:23.102 (0.8 sec later)

   → Double-click form submission or API retry logic
   ```
6. **Export**: Download duplicate records CSV
7. **Action**: User knows exactly what to fix and why
   - Fix: Add form submission debouncing
   - Fix: Implement idempotency keys for API
   - Review: Daily batch import process

**Total time: < 60 seconds from upload to actionable insight**

---

## Risk Mitigation (MVP Focus)

| Risk | Likelihood | MVP Mitigation |
|------|------------|----------------|
| Slow performance on large files | Medium | Set 50MB limit, show warning at 100K+ rows |
| Pattern detection too generic | Medium | Use real examples from data (not templates) |
| File parsing errors | High | Robust try/catch, clear error messages |
| User confusion | Low | Single-page linear flow, tooltips |
| Memory issues | Medium | Use pandas efficiently, no data duplication |

---

## Definition of Done (MVP Release Checklist)

### Functionality
- [ ] Upload CSV and Excel files successfully
- [ ] Display data preview correctly
- [ ] Column selection works with all/clear buttons
- [ ] Duplicate detection produces accurate results
- [ ] All 4 patterns detected and displayed with examples
- [ ] Timestamp columns auto-detected correctly
- [ ] Temporal pattern analysis shows time gaps accurately
- [ ] Export generates valid CSV files
- [ ] Error handling for corrupted/invalid files

### Quality
- [ ] Tested on 5 different real-world datasets
- [ ] No crashes on valid inputs
- [ ] Results match manual verification
- [ ] Fast enough per performance requirements
- [ ] Works on Windows and Linux (Mac optional for MVP)

### Documentation
- [ ] README with installation steps
- [ ] Usage instructions in app
- [ ] Tooltips for all options
- [ ] Example datasets included

### Deployment
- [ ] Can run locally with single command
- [ ] requirements.txt complete
- [ ] No manual configuration needed

---

## Post-MVP Roadmap (Quick Wins)

Once MVP is validated, add these in priority order:

1. **Visual Chart** (1 day): Bar chart showing duplicate group sizes
2. **Better Examples** (2 days): Show more context around examples
3. **Column Statistics** (2 days): Which columns contribute most to duplicates
4. **Case Toggle** (1 day): Let user toggle case sensitivity interactively without re-running
5. **Multi-sheet Excel** (1 day): Let user choose which sheet to analyze

Each adds incremental value without disrupting core simplicity.

---

## Why This MVP Will Succeed

1. **Speed**: Results in seconds, not minutes
2. **Clarity**: Plain language insights, not technical jargon
3. **Examples**: Real data examples make it concrete
4. **Actionable**: Users know exactly what to fix
5. **Simple**: Single-page flow, no learning curve
6. **Focused**: Does one thing exceptionally well
7. **Temporal Intelligence**: Timestamp analysis reveals the "when" that explains the "why"

**The MVP delivers 80% of the value in 20% of the effort.**

The timestamp analysis feature is particularly powerful because:
- **Automatic**: No user configuration needed - just works
- **Revealing**: Time gaps often reveal the exact root cause (API issue vs. batch job vs. manual error)
- **Specific**: Points to exact system components to investigate
- **Fast**: Adds only 1-2 seconds to analysis time

---

## Key Differentiator (Even at MVP Level)

Most duplicate checkers show:
> "You have 2,220 duplicates (21.2%)"

This MVP shows:
> "You have 2,220 duplicates (21.2%):
> - 1,200 are exact copies (likely re-imports on Jan 15)
> - 890 are formatting issues (' John' vs 'John')
> - 450 are shared emails (8 people using info@company.com)
> - 1,456 created within 1 second (API double-submission)
>
> Here's row 45 and 127 showing the formatting issue:
> [actual data examples displayed]
>
> Here's Customer CUST-5521 created 3 times in 0.8 seconds:
> - 2024-01-15 14:30:22.341
> - 2024-01-15 14:30:22.698 (0.4s later)
> - 2024-01-15 14:30:23.102 (0.8s later)
> → Fix: Add form debouncing and API idempotency"

**That's the difference. That's the value.**
