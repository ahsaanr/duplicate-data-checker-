# Duplicate Data Checker

An intelligent data quality analysis tool that detects, quantifies, and analyzes duplicate records in CSV and Excel files. Goes beyond simple duplicate detection by providing pattern analysis and temporal insights to help you understand *why* duplicates exist.

## Features

- **Fast Duplicate Detection**: Analyze up to 500K rows in seconds
- **Smart Column Selection**: Choose which columns define uniqueness
- **Pattern Analysis**: Identifies 4 core duplicate patterns:
  - Exact duplicates
  - Near-duplicates (formatting issues)
  - Partial duplicates (subset matching)
  - Temporal patterns (timestamp analysis)
- **Automatic Timestamp Detection**: Finds date/time columns and analyzes when duplicates were created
- **Rich Statistics**: Complete metrics including duplication rates, redundancy, and group analysis
- **Example-Driven Insights**: See real examples from your data with root cause analysis
- **Multiple Export Options**: Download duplicate records, unique records, or full analysis reports
- **Beautiful UI**: Professional T-Mobile-themed interface with Streamlit

## Quick Start

### Installation

1. Clone or download this repository
2. Install dependencies:

```bash
pip install -r requirements.txt
```

### Running the Application

Launch the app with a single command:

```bash
streamlit run app.py
```

The application will open in your default web browser at `http://localhost:8501`

## Usage Guide

### 1. Upload Your File

- Supported formats: CSV (.csv), Excel (.xlsx, .xls)
- Maximum file size: 50MB
- Automatic delimiter and encoding detection for CSVs

### 2. Preview Your Data

- Review the first 10 rows to confirm correct parsing
- See total row count, column count, and memory usage

### 3. Select Columns

- Choose which columns to check for duplicates
- Use "Select All" or "Clear All" for quick selection
- Configure detection options:
  - **Ignore case**: Treat "ABC" and "abc" as identical
  - **Trim whitespace**: Ignore leading/trailing spaces

### 4. Analyze

Click "ANALYZE DUPLICATES" and get results in seconds:

- **Core Statistics**: Total rows, unique rows, duplicate rows, redundancy
- **Pattern Analysis**: Understand why duplicates exist with concrete examples
- **Temporal Analysis**: See when duplicates were created (if timestamps exist)
- **Duplicate Data View**: Browse all duplicate groups interactively

### 5. Export

Download your results:
- Duplicate records (CSV)
- Unique records only (CSV)

## Understanding the Results

### Core Statistics

- **Total Rows**: Complete record count in your dataset
- **Unique Rows**: Records that appear only once
- **Duplicate Rows**: Records that have one or more copies
- **Duplicate Groups**: Number of distinct duplicate sets
- **Redundancy**: Excess copies (total duplicates - originals)

### Pattern Analysis

#### Pattern 1: Exact Duplicates
Completely identical records. Usually caused by:
- Accidental re-imports
- Double-form submissions
- System errors during data processing

#### Pattern 2: Near-Duplicates (Formatting)
Records that differ only in case or whitespace. Usually caused by:
- Inconsistent data entry
- Lack of input validation
- Multiple data sources with different formatting

#### Pattern 3: Partial Duplicates
Records that match on some columns but not others. Usually caused by:
- Shared accounts or credentials
- Test data
- Business rules allowing certain field duplications

#### Pattern 4: Temporal Patterns
Analyzes *when* duplicates were created:

- **Immediate (< 1 second)**: API race conditions, double-click submissions
- **Quick (1-60 seconds)**: User clicking multiple times, retry logic
- **Same Minute/Hour**: Batch processing issues
- **Same Day**: Daily job errors, manual re-entry
- **Regular Intervals**: Scheduled job bugs (e.g., every 24 hours)
- **Scattered**: Random causes, manual errors

## Technical Details

### Performance

- **Target**: < 5 seconds for 100K rows
- **Comfortable**: Up to 100K rows
- **Acceptable**: Up to 500K rows (with warning)
- **Not supported**: > 500K rows (will show error)

### Technology Stack

- **Python 3.9+**
- **Streamlit 1.28+**: Web interface
- **Pandas 2.0+**: Data processing
- **Plotly 5.17+**: Visualizations
- **openpyxl 3.1+**: Excel file reading
- **python-dateutil 2.8+**: Flexible timestamp parsing

### Project Structure

```
dupes_chk/
├── app.py                      # Main Streamlit application
├── requirements.txt            # Python dependencies
├── utils/
│   ├── file_handler.py        # File upload and parsing
│   ├── duplicate_detector.py  # Core detection logic
│   ├── pattern_analyzer.py    # Pattern analysis
│   └── timestamp_analyzer.py  # Temporal pattern analysis
├── README.md                  # This file
├── mvp.md                     # MVP specification
├── scope.md                   # Project scope
└── design.md                  # UI design specification
```

## Example Workflow

### Scenario: E-commerce Customer Database

1. **Upload**: `customers.csv` (15,000 rows, 8 columns)
2. **Select**: email, phone, customer_id columns
3. **Analyze**: Results in 4 seconds
4. **Results**:
   - 21.5% duplicates found (3,225 rows)
   - 1 timestamp column detected: `created_at`
   - **Pattern 1**: 1,200 exact duplicates (likely re-imports)
   - **Pattern 2**: 890 formatting issues
   - **Pattern 3**: 450 shared email addresses
   - **Pattern 4**: 45.2% created within 1 second → API double-submission issue

5. **Action**: User knows exactly what to fix:
   - Add form submission debouncing
   - Implement API idempotency keys
   - Review daily batch import process

## Troubleshooting

### File Upload Issues

**Problem**: "Error parsing CSV file"
- **Solution**: Check file encoding (should be UTF-8 or Latin-1)
- **Solution**: Verify delimiter (comma, tab, semicolon supported)

**Problem**: "File too large"
- **Solution**: File must be under 50MB
- **Solution**: Split large files or sample your data

### Performance Issues

**Problem**: Analysis taking too long
- **Solution**: Reduce number of selected columns
- **Solution**: Ensure file size is under 500K rows
- **Solution**: Use fewer detection options

### No Timestamp Columns Detected

**Problem**: "0 timestamp columns detected" but you have dates
- **Solution**: Ensure column names include: created, updated, date, time, timestamp
- **Solution**: Ensure date format is parseable (ISO 8601, MM/DD/YYYY, etc.)

## Contributing

This is an MVP implementation. Future enhancements could include:

- Fuzzy matching for near-duplicates
- Multi-file comparison
- Database connections
- API access
- Custom pattern rules
- Advanced visualizations
- Scheduled analysis
- Collaborative features

## License

MIT License - Feel free to use and modify as needed.

## Support

For issues, questions, or feature requests, please create an issue in the project repository.

---

**Built with ❤️ using Streamlit and Python**

*Fast, intelligent duplicate detection with actionable insights.*
