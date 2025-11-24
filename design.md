# Duplicate Data Checker - UI Design Specification

## Color Palette (T-Mobile Theme)
- **Primary**: Magenta `#E20074` (█)
- **Secondary**: Black `#000000` (■)
- **Background**: White `#FFFFFF` (░)
- **Text**: Dark Gray `#2D2D2D` (▓)
- **Accents**: Light Gray `#F5F5F5` (░)

---

## Main Application Layout

```
╔═══════════════════════════════════════════════════════════════════════════════════════╗
║  █████  DUPLICATE DATA CHECKER                                    [Help] [Settings]   ║
║  █████  Intelligent Data Quality Analysis                                             ║
╠═══════════════════════════════════════════════════════════════════════════════════════╣
║                                                                                       ║
║  ┌─────────────────────────────────────────────────────────────────────────────────┐ ║
║  │  1. FILE UPLOAD                                                                 │ ║
║  │  ┌───────────────────────────────────────────────────────────────────────────┐ │ ║
║  │  │                                                                           │ │ ║
║  │  │         📁  Drag & Drop or Click to Upload                                │ │ ║
║  │  │                                                                           │ │ ║
║  │  │         Supported: CSV, XLSX (Max 50MB)                                   │ │ ║
║  │  │                                                                           │ │ ║
║  │  └───────────────────────────────────────────────────────────────────────────┘ │ ║
║  │                                                                                 │ ║
║  │  ✓ customers.csv loaded  │  10,450 rows  │  12 columns                         │ ║
║  └─────────────────────────────────────────────────────────────────────────────────┘ ║
║                                                                                       ║
║  ┌─────────────────────────────────────────────────────────────────────────────────┐ ║
║  │  2. DATA PREVIEW                                                                │ ║
║  │  ╔═══════╤════════════╤═══════════════════╤═════════════╤══════════╤═════════╗ │ ║
║  │  ║ Row # │ customer_id│ name              │ email       │ phone    │ ...     ║ │ ║
║  │  ╠═══════╪════════════╪═══════════════════╪═════════════╪══════════╪═════════╣ │ ║
║  │  ║   1   │ CUST-0001  │ John Smith        │ john@ex.com │ 555-0100 │ ...     ║ │ ║
║  │  ║   2   │ CUST-0002  │ Jane Doe          │ jane@ex.com │ 555-0101 │ ...     ║ │ ║
║  │  ║   3   │ CUST-0003  │ Bob Johnson       │ bob@ex.com  │ 555-0102 │ ...     ║ │ ║
║  │  ║  ...  │    ...     │       ...         │     ...     │   ...    │ ...     ║ │ ║
║  │  ╚═══════╧════════════╧═══════════════════╧═════════════╧══════════╧═════════╝ │ ║
║  │                                                           [Show More Rows ▼]     │ ║
║  └─────────────────────────────────────────────────────────────────────────────────┘ ║
║                                                                                       ║
║  ┌─────────────────────────────────────────────────────────────────────────────────┐ ║
║  │  3. COLUMN SELECTION                                                            │ ║
║  │                                                                                 │ ║
║  │  Select columns to check for duplicates:    [Select All]  [Clear All]          │ ║
║  │                                                                                 │ ║
║  │  ☑ customer_id     ☑ name           ☑ email         ☑ phone                    │ ║
║  │  ☐ address         ☐ city           ☐ state         ☐ zip_code                 │ ║
║  │  ☑ created_at      ☐ updated_at     ☐ status        ☐ notes                    │ ║
║  │                                                                                 │ ║
║  │  Options:  ☑ Ignore case    ☑ Trim whitespace                                  │ ║
║  │                                                                                 │ ║
║  │  █████████████████  ANALYZE DUPLICATES  ████████████████                        │ ║
║  └─────────────────────────────────────────────────────────────────────────────────┘ ║
╚═══════════════════════════════════════════════════════════════════════════════════════╝
```

---

## Results Dashboard (After Analysis)

```
╔═══════════════════════════════════════════════════════════════════════════════════════╗
║  █████  ANALYSIS RESULTS                                      [Export] [New Analysis] ║
╠═══════════════════════════════════════════════════════════════════════════════════════╣
║                                                                                       ║
║  ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓ ║
║  ┃  📊 CORE STATISTICS                                                             ┃ ║
║  ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫ ║
║  ┃                                                                                 ┃ ║
║  ┃  ┌──────────────────────┐  ┌──────────────────────┐  ┌──────────────────────┐ ┃ ║
║  ┃  │  TOTAL ROWS          │  │  UNIQUE ROWS         │  │  DUPLICATE ROWS      │ ┃ ║
║  ┃  │                      │  │                      │  │                      │ ┃ ║
║  ┃  │      10,450          │  │      8,230           │  │      2,220           │ ┃ ║
║  ┃  │                      │  │     (78.8%)          │  │     (21.2%)          │ ┃ ║
║  ┃  └──────────────────────┘  └──────────────────────┘  └──────────────────────┘ ┃ ║
║  ┃                                                                                 ┃ ║
║  ┃  ┌──────────────────────┐  ┌──────────────────────┐  ┌──────────────────────┐ ┃ ║
║  ┃  │  DUPLICATE GROUPS    │  │  REDUNDANCY          │  │  DUPLICATION RATE    │ ┃ ║
║  ┃  │                      │  │                      │  │                      │ ┃ ║
║  ┃  │        892           │  │   1,328 rows         │  │  ████████░░░░  21%   │ ┃ ║
║  ┃  │                      │  │     (12.7%)          │  │                      │ ┃ ║
║  ┃  └──────────────────────┘  └──────────────────────┘  └──────────────────────┘ ┃ ║
║  ┃                                                                                 ┃ ║
║  ┃  ⏰ TIMESTAMP COLUMNS DETECTED: 1 (created_at)                                 ┃ ║
║  ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛ ║
║                                                                                       ║
║  ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓ ║
║  ┃  🔍 PATTERN ANALYSIS                                                            ┃ ║
║  ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫ ║
║  ┃                                                                                 ┃ ║
║  ┃  ┌────────────────────────────────────────────────────────────────────────┐    ┃ ║
║  ┃  │  PATTERN 1: EXACT DUPLICATES                              [View All ▶] │    ┃ ║
║  ┃  ├────────────────────────────────────────────────────────────────────────┤    ┃ ║
║  ┃  │  Count: 1,200 rows (54.1% of duplicates)                              │    ┃ ║
║  ┃  │  Severity: █████ HIGH                                                  │    ┃ ║
║  ┃  │                                                                        │    ┃ ║
║  ┃  │  Description: Completely identical records across all selected columns │    ┃ ║
║  ┃  │                                                                        │    ┃ ║
║  ┃  │  Example Group 1:                                                      │    ┃ ║
║  ┃  │  ┌──────┬─────────────┬────────────┬─────────────────────┐            │    ┃ ║
║  ┃  │  │ Row  │ customer_id │ email      │ created_at          │            │    ┃ ║
║  ┃  │  ├──────┼─────────────┼────────────┼─────────────────────┤            │    ┃ ║
║  ┃  │  │ 1205 │ CUST-5521   │ j@mail.com │ 2024-01-15 14:30:22 │            │    ┃ ║
║  ┃  │  │ 1206 │ CUST-5521   │ j@mail.com │ 2024-01-15 14:30:22 │            │    ┃ ║
║  ┃  │  └──────┴─────────────┴────────────┴─────────────────────┘            │    ┃ ║
║  ┃  │                                                                        │    ┃ ║
║  ┃  │  💡 Root Cause: Likely caused by accidental re-import, double-        │    ┃ ║
║  ┃  │     submission, or system error during data processing                │    ┃ ║
║  ┃  └────────────────────────────────────────────────────────────────────────┘    ┃ ║
║  ┃                                                                                 ┃ ║
║  ┃  ┌────────────────────────────────────────────────────────────────────────┐    ┃ ║
║  ┃  │  PATTERN 2: NEAR-DUPLICATES (Formatting Issues)          [View All ▶] │    ┃ ║
║  ┃  ├────────────────────────────────────────────────────────────────────────┤    ┃ ║
║  ┃  │  Count: 890 rows (40.1% of duplicates)                                │    ┃ ║
║  ┃  │  Severity: ███░░ MEDIUM                                                │    ┃ ║
║  ┃  │                                                                        │    ┃ ║
║  ┃  │  Description: Records differ only by case or whitespace                │    ┃ ║
║  ┃  │                                                                        │    ┃ ║
║  ┃  │  Example:                                                              │    ┃ ║
║  ┃  │  ┌──────┬──────────────┬──────────────────────────┐                   │    ┃ ║
║  ┃  │  │ Row  │ name         │ email                    │                   │    ┃ ║
║  ┃  │  ├──────┼──────────────┼──────────────────────────┤                   │    ┃ ║
║  ┃  │  │  45  │ "John Doe"   │ "john.doe@email.com"     │                   │    ┃ ║
║  ┃  │  │ 203  │ "john doe"   │ " john.doe@email.com"    │                   │    ┃ ║
║  ┃  │  └──────┴──────────────┴──────────────────────────┘                   │    ┃ ║
║  ┃  │                                                                        │    ┃ ║
║  ┃  │  💡 Root Cause: Data entry inconsistency, lack of input validation    │    ┃ ║
║  ┃  │  ✓ Fix: Add input validation and auto-trimming on forms               │    ┃ ║
║  ┃  └────────────────────────────────────────────────────────────────────────┘    ┃ ║
║  ┃                                                                                 ┃ ║
║  ┃  ┌────────────────────────────────────────────────────────────────────────┐    ┃ ║
║  ┃  │  PATTERN 3: PARTIAL DUPLICATES (Subset Matching)         [View All ▶] │    ┃ ║
║  ┃  ├────────────────────────────────────────────────────────────────────────┤    ┃ ║
║  ┃  │  Count: 450 rows (20.3% of duplicates)                                │    ┃ ║
║  ┃  │  Severity: ███░░ MEDIUM                                                │    ┃ ║
║  ┃  │                                                                        │    ┃ ║
║  ┃  │  Description: Records duplicate on subset of selected columns          │    ┃ ║
║  ┃  │  High duplication column: email (123 shared instances)                │    ┃ ║
║  ┃  │                                                                        │    ┃ ║
║  ┃  │  Example:                                                              │    ┃ ║
║  ┃  │  Rows 12, 45, 89 share same email: "admin@company.com"                │    ┃ ║
║  ┃  │  ┌──────┬─────────────────┬────────────────────┐                      │    ┃ ║
║  ┃  │  │ Row  │ name            │ email              │                      │    ┃ ║
║  ┃  │  ├──────┼─────────────────┼────────────────────┤                      │    ┃ ║
║  ┃  │  │  12  │ "John Admin"    │ "admin@company.com"│                      │    ┃ ║
║  ┃  │  │  45  │ "Jane Admin"    │ "admin@company.com"│                      │    ┃ ║
║  ┃  │  │  89  │ "Admin User"    │ "admin@company.com"│                      │    ┃ ║
║  ┃  │  └──────┴─────────────────┴────────────────────┘                      │    ┃ ║
║  ┃  │                                                                        │    ┃ ║
║  ┃  │  💡 Root Cause: Shared account, test data, or business rule issue     │    ┃ ║
║  ┃  └────────────────────────────────────────────────────────────────────────┘    ┃ ║
║  ┃                                                                                 ┃ ║
║  ┃  ┌────────────────────────────────────────────────────────────────────────┐    ┃ ║
║  ┃  │  PATTERN 4: TEMPORAL PATTERNS (Timestamp Analysis)       [View All ▶] │    ┃ ║
║  ┃  ├────────────────────────────────────────────────────────────────────────┤    ┃ ║
║  ┃  │  Analyzing timestamp column: created_at                                │    ┃ ║
║  ┃  │  Count: 1,456 rows analyzed (65.6% of duplicates have timestamps)     │    ┃ ║
║  ┃  │                                                                        │    ┃ ║
║  ┃  │  ⏰ TEMPORAL PATTERN DISTRIBUTION:                                     │    ┃ ║
║  ┃  │                                                                        │    ┃ ║
║  ┃  │  ┌──────────────────────────────────────────────┬──────┬──────────┐   │    ┃ ║
║  ┃  │  │ Pattern Type                                 │ Count│ Percent  │   │    ┃ ║
║  ┃  │  ├──────────────────────────────────────────────┼──────┼──────────┤   │    ┃ ║
║  ┃  │  │ Immediate (< 1 second)                       │  658 │ 45.2% ███│   │    ┃ ║
║  ┃  │  │ Quick (1-60 seconds)                         │  337 │ 23.1% ██░│   │    ┃ ║
║  ┃  │  │ Same Minute (1-5 minutes)                    │  147 │ 10.1% █░░│   │    ┃ ║
║  ┃  │  │ Same Hour (5-60 minutes)                     │  108 │  7.4% █░░│   │    ┃ ║
║  ┃  │  │ Same Day (> 1 hour, < 24 hours)              │  131 │  9.0% █░░│   │    ┃ ║
║  ┃  │  │ Scattered (> 24 hours, random)               │   75 │  5.2% ░░░│   │    ┃ ║
║  ┃  │  └──────────────────────────────────────────────┴──────┴──────────┘   │    ┃ ║
║  ┃  │                                                                        │    ┃ ║
║  ┃  │  📊 Key Finding: 45.2% of duplicates created within 1 second          │    ┃ ║
║  ┃  │     Average time gap: 28.3 seconds                                    │    ┃ ║
║  ┃  │     Most common gap: 0.5 seconds (mode)                               │    ┃ ║
║  ┃  │                                                                        │    ┃ ║
║  ┃  │  Example - Immediate Duplicates (< 1 second apart):                   │    ┃ ║
║  ┃  │  ┌──────┬─────────────┬─────────────────────┬───────────────┐        │    ┃ ║
║  ┃  │  │ Row  │ customer_id │ created_at          │ Time Gap      │        │    ┃ ║
║  ┃  │  ├──────┼─────────────┼─────────────────────┼───────────────┤        │    ┃ ║
║  ┃  │  │ 1205 │ CUST-5521   │ 2024-01-15 14:30:22 │ [original]    │        │    ┃ ║
║  ┃  │  │ 1206 │ CUST-5521   │ 2024-01-15 14:30:22 │ 0.3 sec ⚡    │        │    ┃ ║
║  ┃  │  │ 1207 │ CUST-5521   │ 2024-01-15 14:30:23 │ 1.0 sec ⚡    │        │    ┃ ║
║  ┃  │  └──────┴─────────────┴─────────────────────┴───────────────┘        │    ┃ ║
║  ┃  │                                                                        │    ┃ ║
║  ┃  │  💡 Root Cause: Duplicates created within milliseconds suggest API    │    ┃ ║
║  ┃  │     endpoint being called multiple times (double-click submission)    │    ┃ ║
║  ┃  │     or race condition in concurrent processing                        │    ┃ ║
║  ┃  │                                                                        │    ┃ ║
║  ┃  │  ✓ Recommendations:                                                   │    ┃ ║
║  ┃  │    • Add request deduplication/idempotency keys                       │    ┃ ║
║  ┃  │    • Implement form submission debouncing                             │    ┃ ║
║  ┃  │    • Review concurrent API request handling                           │    ┃ ║
║  ┃  └────────────────────────────────────────────────────────────────────────┘    ┃ ║
║  ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛ ║
║                                                                                       ║
║  ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓ ║
║  ┃  📋 DUPLICATE DATA VIEW                                          [Search: ___] ┃ ║
║  ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫ ║
║  ┃  ╔════════╤══════╤═════════════╤═══════════════╤═════════════╤════════════╗   ┃ ║
║  ┃  ║ Group  │ Row  │ customer_id │ name          │ email       │ created_at ║   ┃ ║
║  ┃  ╠════════╪══════╪═════════════╪═══════════════╪═════════════╪════════════╣   ┃ ║
║  ┃  ║ █ G001 │ 1205 │ CUST-5521   │ John Smith    │ john@ex.com │ 2024-01-15 ║   ┃ ║
║  ┃  ║   G001 │ 1206 │ CUST-5521   │ John Smith    │ john@ex.com │ 2024-01-15 ║   ┃ ║
║  ┃  ║   G001 │ 1207 │ CUST-5521   │ John Smith    │ john@ex.com │ 2024-01-15 ║   ┃ ║
║  ┃  ╟────────┼──────┼─────────────┼───────────────┼─────────────┼────────────╢   ┃ ║
║  ┃  ║ █ G002 │   45 │ CUST-0023   │ Jane Doe      │ jane@ex.com │ 2024-01-12 ║   ┃ ║
║  ┃  ║   G002 │  203 │ CUST-0023   │ Jane Doe      │ jane@ex.com │ 2024-01-12 ║   ┃ ║
║  ┃  ╟────────┼──────┼─────────────┼───────────────┼─────────────┼────────────╢   ┃ ║
║  ┃  ║  ...   │  ... │     ...     │      ...      │     ...     │    ...     ║   ┃ ║
║  ┃  ╚════════╧══════╧═════════════╧═══════════════╧═════════════╧════════════╝   ┃ ║
║  ┃                                                                                 ┃ ║
║  ┃  Showing 1,000 of 2,220 duplicate rows  [Sort ▼] [Filter ⚙]  [Load More...]  ┃ ║
║  ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛ ║
║                                                                                       ║
║  ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓ ║
║  ┃  💾 EXPORT OPTIONS                                                              ┃ ║
║  ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫ ║
║  ┃                                                                                 ┃ ║
║  ┃  ███████  Summary Report (CSV)      ███████  Duplicate Records (CSV)           ┃ ║
║  ┃  ███████  Detailed Analysis (Excel) ███████  Unique Records Only (CSV)         ┃ ║
║  ┃                                                                                 ┃ ║
║  ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛ ║
║                                                                                       ║
╚═══════════════════════════════════════════════════════════════════════════════════════╝
```

---

## Mobile/Responsive View (Stacked Layout)

```
╔═══════════════════════════════════════╗
║  █████  DUPLICATE DATA CHECKER        ║
║  █████  Data Quality Analysis         ║
╠═══════════════════════════════════════╣
║                                       ║
║  ┌───────────────────────────────────┐║
║  │ 📁 FILE UPLOAD                    │║
║  │                                   │║
║  │  [Tap to Upload]                  │║
║  └───────────────────────────────────┘║
║                                       ║
║  ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓║
║  ┃ 📊 STATISTICS                    ┃║
║  ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫║
║  ┃                                  ┃║
║  ┃  TOTAL ROWS:      10,450         ┃║
║  ┃  UNIQUE:           8,230 (78.8%) ┃║
║  ┃  DUPLICATES:       2,220 (21.2%) ┃║
║  ┃                                  ┃║
║  ┃  DUPLICATION RATE:               ┃║
║  ┃  ████████░░░░  21%               ┃║
║  ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛║
║                                       ║
║  ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓║
║  ┃ ⏰ TEMPORAL PATTERNS              ┃║
║  ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫║
║  ┃                                  ┃║
║  ┃  Immediate (< 1s):               ┃║
║  ┃    658 rows (45.2%) ███          ┃║
║  ┃                                  ┃║
║  ┃  Quick (1-60s):                  ┃║
║  ┃    337 rows (23.1%) ██░          ┃║
║  ┃                                  ┃║
║  ┃  Same Minute:                    ┃║
║  ┃    147 rows (10.1%) █░░          ┃║
║  ┃                                  ┃║
║  ┃  Same Hour:                      ┃║
║  ┃    108 rows (7.4%) █░░           ┃║
║  ┃                                  ┃║
║  ┃  [View Details ▼]                ┃║
║  ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛║
║                                       ║
╚═══════════════════════════════════════╝
```

---

## Component Details

### 1. Statistics Dashboard Card
- **Purpose**: Display key metrics at-a-glance
- **Layout**: 3x2 grid of metric cards
- **Colors**:
  - Card background: White `#FFFFFF`
  - Border: Light Gray `#E0E0E0`
  - Numbers: T-Mobile Magenta `#E20074`
  - Labels: Dark Gray `#2D2D2D`
  - Progress bars: Magenta fill, Gray background

### 2. Pattern Analysis Section
- **Purpose**: Show detailed breakdown of 4 pattern types
- **Layout**: Expandable accordion cards, stacked vertically
- **Each Card Contains**:
  - Pattern name and icon
  - Count and percentage
  - Severity indicator (color-coded bar)
  - Description text
  - Example data table (3-5 rows)
  - Root cause analysis
  - Recommendations
- **Colors**:
  - Card header: Magenta gradient
  - Severity High: Red `#D32F2F`
  - Severity Medium: Orange `#F57C00`
  - Severity Low: Green `#388E3C`

### 3. Temporal Pattern Visualization
- **Purpose**: Show distribution of timing patterns for duplicates
- **Layout**: Horizontal bar chart with labels
- **Data Points**:
  - Immediate (< 1 second)
  - Quick (1-60 seconds)
  - Same Minute (1-5 minutes)
  - Same Hour (5-60 minutes)
  - Same Day (> 1 hour)
  - Scattered (> 24 hours)
- **Colors**:
  - Bars: Magenta gradient
  - Background: White
  - Grid lines: Light Gray

### 4. Duplicate Data Table
- **Purpose**: Interactive view of all duplicate records
- **Features**:
  - Group ID column (visual indicator for first row)
  - Sortable columns
  - Search/filter functionality
  - Pagination (1000 rows at a time)
- **Colors**:
  - Header: Magenta background, white text
  - First row of group: Light magenta highlight
  - Alternating rows: White/Light gray
  - Borders: Gray

### 5. Export Section
- **Purpose**: Download analysis results
- **Layout**: 4 buttons in 2x2 grid
- **Button Types**:
  - Summary Report (CSV)
  - Detailed Analysis (Excel)
  - Duplicate Records (CSV)
  - Unique Records (CSV)
- **Colors**:
  - Buttons: Magenta background, white text
  - Hover state: Darker magenta

---

## Interaction States

### Button States
```
Normal:     ███████  BUTTON TEXT  ███████
Hover:      ███████  BUTTON TEXT  ███████  (darker magenta)
Pressed:    ███████  BUTTON TEXT  ███████  (darkest magenta)
Disabled:   ░░░░░░░  BUTTON TEXT  ░░░░░░░  (gray)
```

### Loading State
```
┌─────────────────────────────────────┐
│  ⟳ Analyzing duplicates...          │
│                                     │
│  ████████████░░░░░░░░░░░  58%       │
│                                     │
│  Processing 5,678 of 10,450 rows... │
└─────────────────────────────────────┘
```

### Error State
```
┌─────────────────────────────────────┐
│  ⚠ Error: Unable to parse file     │
│                                     │
│  The file appears to be corrupted   │
│  or in an unsupported format.       │
│                                     │
│  [Try Again]  [Upload New File]     │
└─────────────────────────────────────┘
```

---

## Typography

- **Headings**: Bold, 18-24px
- **Body Text**: Regular, 14px
- **Metrics/Numbers**: Bold, 28-36px (for large statistics)
- **Labels**: Regular, 12px
- **Font Family**: System fonts (Helvetica Neue, Arial, sans-serif)

---

## Spacing & Layout

- **Container Width**: Max 1200px, centered
- **Card Padding**: 24px
- **Section Spacing**: 32px between major sections
- **Grid Gap**: 16px between cards in grid
- **Button Padding**: 12px vertical, 24px horizontal

---

## Accessibility Features

- High contrast ratios (WCAG AAA compliance)
- Focus indicators for keyboard navigation
- Screen reader labels for all interactive elements
- Alternative text for all visual indicators
- Tooltip descriptions for icons

---

## Design Notes

1. **Magenta █ symbols** represent T-Mobile's primary brand color
2. **Box drawing characters** (╔═╗║╚╝) create clean, professional borders
3. **Progress bars** use █ for filled portions, ░ for empty
4. **Expandable sections** indicated by ▶ / ▼ arrows
5. **Icons** use emoji for clarity: 📊 📁 ⏰ 💡 ✓ ⚡ ⚠
6. **First row markers** in duplicate groups use █ to highlight originals
7. **Clean hierarchy** with clearly defined sections and visual separation
