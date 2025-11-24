# Duplicate Data Checker - Project Scope

## Project Overview
A data quality analysis application that detects, quantifies, and analyzes duplicate records in structured data files. The application goes beyond simple duplicate detection by providing intelligent pattern analysis and root cause insights to help users understand why duplicates occur.

## Core Objectives
1. **Detection**: Identify duplicate records across user-selected columns
2. **Quantification**: Provide statistical metrics on duplicate data volume
3. **Analysis**: Discover patterns and commonalities in duplicate records
4. **Insights**: Generate actionable insights about duplication causes with concrete examples

---

## Functional Requirements

### 1. Data Input & Processing

#### Supported File Formats
- **Text files**: CSV, TSV (tab-separated), pipe-delimited
- **Excel files**: .xlsx, .xls (all sheets accessible)

#### File Handling
- Upload interface with drag-and-drop support
- File size limits (suggest max 50-100MB for performance)
- Automatic format detection and delimiter inference
- Sheet selection for multi-sheet Excel files
- Encoding detection (UTF-8, Latin-1, etc.)

#### Data Preview
- Display first 50-100 rows after upload
- Show column names, data types, and sample values
- Quick statistics per column (null count, unique values, data type distribution)

### 2. Column Selection Interface

#### Selection Options
- **All columns**: Check for exact row-level duplicates
- **Multiple columns**: User selects specific columns to define uniqueness
- **Column grouping**: Ability to create multiple duplicate check scenarios

#### Selection Features
- Checkbox interface for column selection
- Select all / deselect all functionality
- Column reordering for logical grouping
- Save selection presets for recurring analysis

### 3. Duplicate Detection Engine

#### Detection Modes
1. **Exact Match**: All selected columns must match exactly
2. **Case-Insensitive**: Ignore case differences (optional toggle)
3. **Whitespace-Tolerant**: Trim leading/trailing spaces (optional toggle)
4. **Fuzzy Matching** (future enhancement): Similar but not identical values

#### Duplicate Classification
- **Complete duplicates**: All selected columns match
- **Partial duplicates**: Subset of columns match (pattern detection)
- **Near-duplicates**: Similar with minor variations (data quality issues)

### 4. Statistical Output

#### Primary Metrics
- **Total Rows**: Overall record count in dataset
- **Unique Rows**: Records with no duplicates
- **Duplicate Rows**: Records that have one or more copies
- **Duplicate Groups**: Number of distinct duplicate sets
- **Duplication Rate**: Percentage of duplicate rows vs. total rows
- **Redundancy Rate**: Percentage of excess duplicates (total duplicates - unique originals)

#### Detailed Breakdown
- Distribution of duplicate group sizes (e.g., 5 groups with 2 copies, 3 groups with 5 copies)
- Per-column duplication contribution scores
- Timeline view (if timestamp columns exist)

### 5. Pattern Analysis & Insights

This is the **core differentiator** of the application.

#### Pattern Detection Categories

##### A. Structural Patterns
- **Sequential Duplicates**: Duplicates appearing consecutively (suggests batch import issues)
- **Periodic Duplicates**: Duplicates at regular intervals (suggests scheduled job errors)
- **Clustered Duplicates**: Groups of duplicates in specific data ranges

##### B. Data Quality Patterns
- **Formatting Inconsistencies**: Same data with different formatting
  - Example: "John Smith" vs "john smith" vs " John Smith "
- **Partial Data Entry**: Records with progressively more fields filled
  - Example: Row 1 has Name only, Row 2 has Name + Email with same name
- **Encoding Issues**: Character encoding problems creating apparent duplicates
  - Example: "Café" vs "CafÃ©"

##### C. Business Logic Patterns
- **Multi-Entry Pattern**: Same entity entered multiple times with slight variations
  - Example: Customer "ABC Corp" entered as "ABC Corp", "ABC Corporation", "ABC Corp."
- **Temporal Duplicates**: Same event recorded multiple times across dates
  - Example: Order #12345 recorded on 3 different dates
- **Update Without Delete**: Old records not removed when updated
  - Example: Customer address changed but old address row retained

##### D. System Integration Patterns
- **Import Overlaps**: Data imported multiple times from same source
- **Merge Conflicts**: Data from multiple systems creating duplicates
- **Sync Errors**: Bi-directional sync creating duplicate entries

#### Insight Generation

For each detected pattern:

1. **Pattern Name**: Clear, descriptive title
2. **Affected Records**: Count and percentage
3. **Columns Involved**: Which fields contribute to this pattern
4. **Severity Score**: Low/Medium/High impact rating
5. **Concrete Examples**: 2-3 actual examples from the data showing the pattern
6. **Root Cause Hypothesis**: Likely explanation for why this occurs
7. **Remediation Suggestion**: How to prevent or fix this issue

##### Example Output Format:
```
Pattern: Whitespace Formatting Inconsistencies
Affected Records: 234 rows (12.3% of duplicates)
Severity: Medium
Columns: email, phone_number

Description:
Records are duplicated due to inconsistent whitespace in email and phone fields.

Examples:
1. Row 45:  email=" john.doe@example.com"
   Row 127: email="john.doe@example.com"

2. Row 89:  phone_number="555-0100 "
   Row 201: phone_number="555-0100"

Root Cause:
Data entry forms likely not trimming input fields, or data imported from
multiple sources with different cleaning rules.

Recommendation:
- Implement input trimming on data entry forms
- Add data cleaning step in ETL pipeline
- Consider deduplication script focusing on whitespace normalization
```

### 6. Visual Output

#### Dashboard Components
1. **Summary Card**: Key metrics at a glance
2. **Duplication Rate Gauge**: Visual percentage indicator
3. **Pattern Breakdown Chart**: Bar/pie chart showing pattern distribution
4. **Duplicate Group Size Distribution**: Histogram of group sizes
5. **Timeline Chart**: If date columns exist, show duplication over time

#### Data Tables
- **Duplicate Groups Table**: Expandable view of each duplicate set
- **Pattern Examples Table**: Interactive table showing example records for each pattern
- **Column Impact Matrix**: Heatmap showing which column combinations drive duplicates

### 7. Export & Reporting

#### Export Options
- **Summary Report** (PDF/HTML): Executive summary with key findings
- **Detailed Analysis** (Excel): Multiple sheets with all metrics and examples
- **Duplicate Records** (CSV): Only the duplicate rows for remediation
- **Unique Records** (CSV): Deduplicated dataset
- **Pattern Catalog** (JSON): Machine-readable pattern data for further processing

---

## Technical Architecture

### Recommended Stack

#### Backend
- **Python 3.9+**
- **pandas**: Data manipulation and duplicate detection
- **openpyxl/xlrd**: Excel file handling
- **chardet**: Encoding detection
- **scikit-learn**: Pattern clustering and analysis (optional)

#### Frontend Options

**Option A - Streamlit (Recommended for MVP)**
- Rapid development
- Built-in UI components
- Easy deployment
- Python-native (single codebase)

**Option B - Web Application (For Production Scale)**
- **Frontend**: React + TypeScript
- **Backend API**: FastAPI
- **File Storage**: Local filesystem or S3
- More scalable and customizable

#### AI Integration (Optional Enhancement)
- **LLM Integration** (Claude API, GPT-4): Generate natural language insights and recommendations
- **Embedding Models**: For fuzzy matching and semantic duplicate detection

### Data Processing Pipeline

```
1. File Upload → 2. Parse & Validate → 3. Data Preview
                                            ↓
                                    4. Column Selection
                                            ↓
                                    5. Duplicate Detection
                                            ↓
                     ┌──────────────────────┴──────────────────────┐
                     ↓                                               ↓
          6. Statistical Calculation                    7. Pattern Analysis
                     ↓                                               ↓
                     └──────────────────────┬──────────────────────┘
                                            ↓
                              8. Insight Generation (AI-enhanced)
                                            ↓
                              9. Dashboard Display
                                            ↓
                              10. Export Options
```

### Performance Considerations

- **Streaming Processing**: For large files, process in chunks
- **Indexing**: Use hash-based indexing for faster duplicate detection
- **Caching**: Cache results for column selection changes
- **Parallel Processing**: Use multiprocessing for pattern analysis
- **Progress Indicators**: Show processing status for large datasets

---

## User Experience Flow

### Primary User Journey

1. **Landing Page**: Upload file or select example dataset
2. **Data Preview**: Review loaded data, confirm correct parsing
3. **Column Selection**: Choose columns that define uniqueness
4. **Configure Options**: Set case sensitivity, whitespace handling
5. **Run Analysis**: Process with progress indicator
6. **View Results**: Interactive dashboard with metrics and patterns
7. **Explore Patterns**: Drill down into specific duplicate patterns
8. **Export**: Download reports and cleaned data

### Secondary Features

- **Compare Analyses**: Run multiple duplicate checks with different column combinations
- **History**: Save and revisit previous analyses
- **Annotations**: Add notes to patterns for team collaboration
- **Scheduling** (future): Automated duplicate checking on recurring data files

---

## Success Criteria

### Minimum Viable Product (MVP)
- ✅ Support CSV and Excel input
- ✅ Column selection interface
- ✅ Basic duplicate detection (exact match)
- ✅ Core statistics (total, unique, duplicate counts and percentages)
- ✅ At least 3 pattern types detected with examples
- ✅ Export summary report

### Full Feature Release
- ✅ All pattern types implemented
- ✅ AI-generated insights
- ✅ Interactive visualizations
- ✅ Multiple export formats
- ✅ Fuzzy matching capabilities
- ✅ Performance optimization for 1M+ rows

### Future Enhancements
- API access for programmatic use
- Multi-file comparison (detect duplicates across files)
- Real-time monitoring integration
- Custom pattern rule creation
- Automated remediation workflows
- Database connection support (not just files)

---

## Security & Privacy Considerations

- **Data Handling**: All processing done locally or in secure environment
- **No Data Persistence**: User data not stored unless explicitly saved by user
- **File Upload Validation**: Prevent malicious file uploads
- **Rate Limiting**: Prevent abuse if deployed as web service
- **GDPR Compliance**: If handling personal data, ensure proper handling

---

## Development Phases

### Phase 1: Foundation (Week 1-2)
- File upload and parsing
- Basic duplicate detection
- Simple statistics display

### Phase 2: Pattern Detection (Week 3-4)
- Implement pattern detection algorithms
- Pattern categorization
- Example extraction

### Phase 3: Insights & Visualization (Week 5-6)
- AI-powered insight generation
- Dashboard creation
- Export functionality

### Phase 4: Polish & Optimization (Week 7-8)
- Performance tuning
- UX improvements
- Testing and bug fixes

---

## Key Differentiators

What makes this app unique:

1. **Intelligence Over Metrics**: Not just "you have duplicates" but "here's WHY you have duplicates"
2. **Actionable Examples**: Every insight backed by real examples from user's data
3. **Root Cause Analysis**: Hypothesize about business/technical causes
4. **Pattern Library**: Learn common duplication patterns across different domains
5. **Educational**: Helps users understand data quality issues in their pipelines

---

## Open Questions for Clarification

1. **User Type**: Individual users, data analysts, or enterprise teams?
2. **Deployment**: Desktop app, web app, or both?
3. **Data Sensitivity**: Will this handle sensitive/PII data requiring special security?
4. **Scale**: Expected typical dataset size?
5. **Collaboration**: Single-user or multi-user with sharing capabilities?
6. **Integration**: Need to integrate with existing tools (databases, BI platforms)?

---

## Risk Assessment

| Risk | Impact | Mitigation |
|------|--------|------------|
| Large file processing slow | High | Implement chunking and streaming |
| Pattern detection too generic | Medium | Use AI to generate contextual insights |
| Complex UI overwhelming users | Medium | Progressive disclosure, guided workflow |
| Diverse file formats cause parsing errors | High | Robust error handling, format validation |
| Insights not actionable enough | High | Include concrete examples and recommendations |

---

## Conclusion

This application addresses a common data quality pain point by not only detecting duplicates but providing the intelligence layer to understand and prevent them. The pattern analysis and insight generation features transform it from a simple utility into a data quality diagnostic tool.

The scope is ambitious but achievable in phases, with clear MVP criteria that deliver immediate value while allowing for sophisticated enhancements.
