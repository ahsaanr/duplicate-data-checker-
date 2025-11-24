# Quick Start Guide

Get the Duplicate Data Checker running in 3 minutes!

## Step 1: Install Dependencies

### Option A: Using Virtual Environment (Recommended)

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
# On Linux/Mac:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Option B: Using System Python

```bash
pip install streamlit pandas openpyxl plotly python-dateutil chardet numpy
```

## Step 2: Run the Application

```bash
streamlit run app.py
```

The app will open automatically in your browser at `http://localhost:8501`

## Step 3: Try It Out!

1. **Upload the sample file**: Use `sample_data.csv` included in this directory
2. **Select columns**: Try selecting `customer_id`, `name`, and `email`
3. **Click "ANALYZE DUPLICATES"**
4. **Explore the results**: See statistics, patterns, and temporal analysis

## What the Sample Data Contains

The `sample_data.csv` includes various duplicate patterns for demonstration:

- **Exact duplicates**: CUST-0001 appears twice with identical data
- **Formatting issues**: "John Smith" vs "JOHN SMITH", whitespace differences
- **Partial duplicates**: Multiple customers sharing `admin@company.com`
- **Temporal patterns**:
  - CUST-0004 duplicated within 1 second (immediate)
  - CUST-0011 duplicated at 24-hour intervals (scheduled job pattern)

## Expected Results

When you analyze `sample_data.csv`:

- **Total Rows**: 20
- **Duplicates**: ~40-50% (depending on column selection)
- **Patterns Detected**: All 4 pattern types
- **Timestamp Column**: `created_at` automatically detected
- **Temporal Insights**: Mix of immediate, same-day, and regular interval patterns

## Troubleshooting

### "Command not found: streamlit"

Make sure you've installed the dependencies:
```bash
pip install streamlit
```

### "ModuleNotFoundError: No module named 'pandas'"

Install all dependencies:
```bash
pip install -r requirements.txt
```

### Port Already in Use

If port 8501 is busy:
```bash
streamlit run app.py --server.port 8502
```

### Virtual Environment Issues on Linux

If `python3 -m venv` fails:
```bash
# Install venv support
sudo apt install python3-venv

# Then create virtual environment
python3 -m venv venv
```

## Next Steps

1. **Try your own data**: Upload your CSV or Excel file
2. **Experiment with options**: Toggle case sensitivity and whitespace trimming
3. **Export results**: Download duplicate records or unique records only
4. **Read the full documentation**: See `README.md` for detailed information

## Tips for Best Results

- **Column Selection**: Choose columns that should be unique together (like email + phone)
- **Large Files**: For files > 100K rows, be patient (may take 5-15 seconds)
- **Timestamp Columns**: Name columns with keywords like `created_at`, `date`, `timestamp` for automatic detection
- **Export Early**: Download results before re-running analysis

## Need Help?

- See `README.md` for comprehensive documentation
- Check `mvp.md` for feature specifications
- Review `design.md` for UI design details

---

**Ready to find duplicates? Run `streamlit run app.py` and get started!**
