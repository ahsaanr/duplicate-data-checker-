"""
Duplicate Data Checker - Main Streamlit Application
Fast, intelligent duplicate detection with pattern analysis and temporal insights.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import time

from utils.file_handler import FileHandler
from utils.duplicate_detector import DuplicateDetector
from utils.pattern_analyzer import PatternAnalyzer
from utils.timestamp_analyzer import TimestampAnalyzer

# Page configuration
st.set_page_config(
    page_title="Duplicate Data Checker",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# T-Mobile theme colors
MAGENTA = "#E20074"
BLACK = "#000000"
LIGHT_GRAY = "#F5F5F5"
DARK_GRAY = "#2D2D2D"

# Custom CSS for T-Mobile styling
st.markdown(f"""
    <style>
    .main-header {{
        background: linear-gradient(90deg, {MAGENTA} 0%, #A50058 100%);
        padding: 1.5rem;
        border-radius: 10px;
        margin-bottom: 2rem;
    }}
    .main-header h1 {{
        color: white;
        margin: 0;
        font-size: 2.5rem;
    }}
    .main-header p {{
        color: white;
        margin: 0;
        opacity: 0.9;
    }}
    .stat-card {{
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid {MAGENTA};
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
    }}
    .stat-number {{
        font-size: 2.5rem;
        font-weight: bold;
        color: {MAGENTA};
        margin: 0;
    }}
    .stat-label {{
        font-size: 1rem;
        color: {DARK_GRAY};
        margin: 0;
    }}
    .pattern-card {{
        background: {LIGHT_GRAY};
        padding: 1.5rem;
        border-radius: 10px;
        margin-bottom: 1rem;
        border: 1px solid #ddd;
    }}
    .severity-high {{
        color: #D32F2F;
        font-weight: bold;
    }}
    .severity-medium {{
        color: #F57C00;
        font-weight: bold;
    }}
    .severity-low {{
        color: #388E3C;
        font-weight: bold;
    }}
    .stButton>button {{
        background-color: {MAGENTA};
        color: white;
        border: none;
        border-radius: 5px;
        padding: 0.75rem 2rem;
        font-size: 1.1rem;
        font-weight: bold;
        width: 100%;
    }}
    .stButton>button:hover {{
        background-color: #A50058;
    }}
    </style>
""", unsafe_allow_html=True)


def format_number(num):
    """Format number with comma separators."""
    return f"{num:,}"


def format_percentage(num):
    """Format percentage to 1 decimal place."""
    return f"{num:.1f}%"


def format_time_gap(seconds):
    """Format time gap in human-readable format."""
    if seconds < 1:
        return f"{seconds:.3f} sec"
    elif seconds < 60:
        return f"{seconds:.1f} sec"
    elif seconds < 3600:
        return f"{seconds/60:.1f} min"
    elif seconds < 86400:
        return f"{seconds/3600:.1f} hrs"
    else:
        return f"{seconds/86400:.1f} days"


def show_header():
    """Display main header."""
    st.markdown("""
        <div class="main-header">
            <h1>📊 DUPLICATE DATA CHECKER</h1>
            <p>Intelligent Data Quality Analysis with Pattern Detection</p>
        </div>
    """, unsafe_allow_html=True)


def show_file_upload():
    """Handle file upload section."""
    st.markdown("### 1. File Upload")

    uploaded_file = st.file_uploader(
        "Choose a CSV or Excel file",
        type=['csv', 'xlsx', 'xls'],
        help="Supported formats: CSV, Excel (.xlsx, .xls). Max size: 50MB"
    )

    return uploaded_file


def show_data_preview(df, info_msg):
    """Display data preview section."""
    st.markdown("### 2. Data Preview")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Rows", format_number(len(df)))
    with col2:
        st.metric("Total Columns", len(df.columns))
    with col3:
        st.metric("Memory Usage", f"{df.memory_usage(deep=True).sum() / (1024*1024):.1f} MB")

    st.success(info_msg)

    # Show preview
    with st.expander("👁️ Show Data Preview (First 10 Rows)", expanded=True):
        st.dataframe(df.head(10), use_container_width=True)


def show_column_selection(df):
    """Handle column selection section."""
    st.markdown("### 3. Column Selection")

    st.write("Select columns to check for duplicates:")

    # Select all / Clear all buttons
    col1, col2 = st.columns([1, 5])
    with col1:
        if st.button("Select All"):
            st.session_state.selected_columns = df.columns.tolist()
    with col2:
        if st.button("Clear All"):
            st.session_state.selected_columns = []

    # Initialize selected columns if not exists
    if 'selected_columns' not in st.session_state:
        st.session_state.selected_columns = df.columns.tolist()

    # Column checkboxes (4 columns layout)
    cols = st.columns(4)
    selected_columns = []

    for idx, col in enumerate(df.columns):
        with cols[idx % 4]:
            if st.checkbox(
                col,
                value=col in st.session_state.selected_columns,
                key=f"col_{col}"
            ):
                selected_columns.append(col)

    # Update session state
    st.session_state.selected_columns = selected_columns

    if len(selected_columns) > 0:
        st.info(f"✓ {len(selected_columns)} columns selected for duplicate checking")
    else:
        st.warning("⚠️ Please select at least one column")

    # Detection options
    st.markdown("#### Detection Options")
    col1, col2 = st.columns(2)
    with col1:
        ignore_case = st.checkbox("Ignore case", value=True, help="Treat 'ABC' and 'abc' as same")
    with col2:
        trim_whitespace = st.checkbox("Trim whitespace", value=True, help="Ignore leading/trailing spaces")

    return selected_columns, ignore_case, trim_whitespace


def show_statistics(stats, timestamp_count):
    """Display core statistics."""
    st.markdown("---")
    st.markdown("## 📊 Analysis Results")

    # Main statistics in cards
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
            <div class="stat-card">
                <p class="stat-number">{format_number(stats['total_rows'])}</p>
                <p class="stat-label">TOTAL ROWS</p>
            </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
            <div class="stat-card">
                <p class="stat-number">{format_number(stats['unique_rows'])}</p>
                <p class="stat-label">UNIQUE ROWS ({format_percentage(stats['unique_percentage'])})</p>
            </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
            <div class="stat-card">
                <p class="stat-number">{format_number(stats['duplicate_rows'])}</p>
                <p class="stat-label">DUPLICATE ROWS ({format_percentage(stats['duplicate_percentage'])})</p>
            </div>
        """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
            <div class="stat-card">
                <p class="stat-number">{format_number(stats['duplicate_groups'])}</p>
                <p class="stat-label">DUPLICATE GROUPS</p>
            </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
            <div class="stat-card">
                <p class="stat-number">{format_number(stats['redundancy'])}</p>
                <p class="stat-label">REDUNDANCY ({format_percentage(stats['redundancy_percentage'])})</p>
            </div>
        """, unsafe_allow_html=True)

    with col3:
        # Duplication rate progress bar
        st.markdown(f"""
            <div class="stat-card">
                <p class="stat-label">DUPLICATION RATE</p>
                <p class="stat-number">{format_percentage(stats['duplicate_percentage'])}</p>
            </div>
        """, unsafe_allow_html=True)

    if timestamp_count > 0:
        st.info(f"⏰ **{timestamp_count}** timestamp column(s) detected for temporal analysis")


def show_patterns(patterns):
    """Display pattern analysis."""
    st.markdown("---")
    st.markdown("## 🔍 Pattern Analysis")

    for idx, pattern in enumerate(patterns):
        with st.expander(
            f"**PATTERN {idx+1}: {pattern['pattern_name']}** - "
            f"{format_number(pattern['count'])} rows ({format_percentage(pattern['percentage'])})",
            expanded=True
        ):
            # Severity
            severity_class = f"severity-{pattern['severity'].lower()}"
            st.markdown(f"**Severity:** <span class='{severity_class}'>{pattern['severity']}</span>",
                       unsafe_allow_html=True)

            # Description
            st.markdown(f"**Description:** {pattern['description']}")

            # Root cause
            if 'root_cause' in pattern:
                st.markdown(f"**💡 Root Cause:** {pattern['root_cause']}")

            # Examples
            if pattern.get('examples') and len(pattern['examples']) > 0:
                st.markdown("**Examples:**")

                if isinstance(pattern['examples'], list):
                    # Handle different example formats
                    for ex_idx, example in enumerate(pattern['examples'][:2]):
                        if isinstance(example, pd.DataFrame):
                            st.dataframe(example, use_container_width=True)
                        elif isinstance(example, dict) and 'dataframe' in example:
                            st.markdown(f"*Example {ex_idx+1}:*")
                            st.dataframe(example['dataframe'], use_container_width=True)

            # Recommendation
            if 'recommendation' in pattern:
                st.markdown(f"**✓ Recommendation:** {pattern['recommendation']}")


def show_temporal_analysis(temporal_analyses):
    """Display temporal pattern analysis."""
    st.markdown("---")
    st.markdown("## ⏰ Temporal Pattern Analysis")

    for analysis in temporal_analyses:
        with st.expander(
            f"**Timestamp Column: {analysis['timestamp_column']}** - "
            f"{format_number(analysis['analyzed_count'])} duplicates analyzed",
            expanded=True
        ):
            if analysis['analyzed_count'] == 0:
                st.warning("No temporal data available for analysis")
                continue

            # Distribution table
            st.markdown("**Temporal Pattern Distribution:**")

            dist_data = []
            for category, count in analysis['temporal_distribution'].items():
                percentage = analysis['temporal_percentages'][category]
                category_labels = {
                    'immediate': 'Immediate (< 1 second)',
                    'quick': 'Quick (1-60 seconds)',
                    'same_minute': 'Same Minute (1-5 min)',
                    'same_hour': 'Same Hour (5-60 min)',
                    'same_day': 'Same Day (> 1 hour)',
                    'scattered': 'Scattered (> 24 hours)'
                }
                dist_data.append({
                    'Pattern': category_labels.get(category, category),
                    'Count': count,
                    'Percentage': f"{percentage:.1f}%"
                })

            dist_df = pd.DataFrame(dist_data)
            st.dataframe(dist_df, use_container_width=True, hide_index=True)

            # Bar chart
            fig = px.bar(
                dist_df,
                x='Pattern',
                y='Count',
                title='Temporal Pattern Distribution',
                color_discrete_sequence=[MAGENTA]
            )
            fig.update_layout(
                xaxis_title="",
                yaxis_title="Number of Duplicates",
                showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True)

            # Key finding
            st.markdown(f"**📊 Key Finding:** {analysis['key_finding']}")

            # Statistics
            stats = analysis['statistics']
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Average Gap", format_time_gap(stats['average_gap_seconds']))
            with col2:
                st.metric("Median Gap", format_time_gap(stats['median_gap_seconds']))
            with col3:
                st.metric("Most Common Gap", format_time_gap(stats['mode_gap_seconds']))

            # Examples
            if analysis['example_groups']:
                st.markdown("**Example Groups:**")
                for ex in analysis['example_groups'][:2]:
                    st.markdown(f"*{ex['category'].title()} Pattern:*")
                    example_df = ex['data'].copy()

                    # Select relevant columns (exclude internal columns)
                    display_cols = [col for col in example_df.columns
                                  if col not in ['is_duplicate', 'duplicate_group_id',
                                               'is_original', 'duplicate_count',
                                               'time_gap_seconds', '_timestamp', 'Time Gap']]

                    # Format time gaps and add to display columns
                    example_df['Time Gap'] = example_df['time_gap_seconds'].apply(
                        lambda x: '[original]' if x == 0 else format_time_gap(x)
                    )
                    display_cols.append('Time Gap')

                    st.dataframe(
                        example_df[display_cols].reset_index(drop=True),
                        use_container_width=True
                    )

            # Insights
            if analysis.get('insights'):
                st.markdown("**🔍 Insights:**")
                for insight_key, insight in analysis['insights'].items():
                    severity_class = f"severity-{insight['severity'].lower()}"
                    st.markdown(f"<span class='{severity_class}'>● {insight['severity']}</span>",
                              unsafe_allow_html=True)
                    st.markdown(f"*{insight['description']}*")

                    if 'likely_causes' in insight:
                        st.markdown("**Likely Causes:**")
                        for cause in insight['likely_causes']:
                            st.markdown(f"  - {cause}")

            # Recommendations
            if analysis.get('recommendations'):
                st.markdown("**✓ Recommendations:**")
                for rec in analysis['recommendations']:
                    st.markdown(f"  - {rec}")


def show_duplicate_data(result_df):
    """Display duplicate data table."""
    st.markdown("---")
    st.markdown("## 📋 Duplicate Data View")

    duplicates = result_df[result_df['is_duplicate']].copy()

    if len(duplicates) == 0:
        st.success("✅ No duplicates found!")
        return

    # Sort by group
    duplicates = duplicates.sort_values(
        by=['duplicate_group_id', 'is_original'],
        ascending=[True, False]
    )

    # Limit display
    display_limit = 1000
    if len(duplicates) > display_limit:
        st.warning(f"Showing first {format_number(display_limit)} of {format_number(len(duplicates))} duplicate rows")
        duplicates = duplicates.head(display_limit)

    # Format for display
    display_df = duplicates.copy()
    display_df['Group ID'] = 'G' + display_df['duplicate_group_id'].astype(int).astype(str).str.zfill(3)
    display_df['Original'] = display_df['is_original'].map({True: '⭐', False: ''})

    # Remove internal columns
    cols_to_remove = ['is_duplicate', 'duplicate_group_id', 'is_original', 'duplicate_count']
    display_cols = ['Group ID', 'Original'] + [col for col in display_df.columns
                                                if col not in cols_to_remove + ['Group ID', 'Original']]

    st.dataframe(
        display_df[display_cols].reset_index(drop=True),
        use_container_width=True,
        height=400
    )


def show_export_options(result_df, stats, patterns, temporal_analyses):
    """Display export options."""
    st.markdown("---")
    st.markdown("## 💾 Export Options")

    col1, col2 = st.columns(2)

    with col1:
        # Export duplicate records
        duplicates = result_df[result_df['is_duplicate']].copy()
        if len(duplicates) > 0:
            csv_duplicates = duplicates.to_csv(index=False)
            st.download_button(
                label="📥 Download Duplicate Records (CSV)",
                data=csv_duplicates,
                file_name=f"duplicate_records_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )

    with col2:
        # Export unique records
        unique = result_df[~result_df['is_duplicate']].copy()
        if len(unique) > 0:
            # Remove internal columns
            cols_to_remove = ['is_duplicate', 'duplicate_group_id', 'is_original', 'duplicate_count']
            unique_clean = unique.drop(columns=cols_to_remove)
            csv_unique = unique_clean.to_csv(index=False)
            st.download_button(
                label="📥 Download Unique Records (CSV)",
                data=csv_unique,
                file_name=f"unique_records_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )


def main():
    """Main application flow."""
    show_header()

    # File upload
    uploaded_file = show_file_upload()

    if uploaded_file is None:
        st.info("👆 Please upload a CSV or Excel file to begin analysis")
        return

    # Load file
    try:
        with st.spinner("Loading file..."):
            df, info_msg = FileHandler.load_file(uploaded_file)

        # Data preview
        show_data_preview(df, info_msg)

        # Column selection
        selected_columns, ignore_case, trim_whitespace = show_column_selection(df)

        if len(selected_columns) == 0:
            st.warning("Please select at least one column to proceed")
            return

        # Analyze button
        st.markdown("---")
        if st.button("🔍 ANALYZE DUPLICATES", key="analyze_btn"):
            analyze_start = time.time()

            with st.spinner("Analyzing duplicates... This may take a few seconds."):
                # Duplicate detection
                detector = DuplicateDetector(
                    df,
                    selected_columns,
                    ignore_case=ignore_case,
                    trim_whitespace=trim_whitespace
                )
                result_df = detector.detect_duplicates()
                stats = detector.get_statistics(result_df)

                # Timestamp detection
                timestamp_analyzer = TimestampAnalyzer(df)
                timestamp_columns = timestamp_analyzer.detect_timestamp_columns()

                # Pattern analysis
                pattern_analyzer = PatternAnalyzer(df, selected_columns, detector)
                patterns = pattern_analyzer.analyze_all_patterns(result_df)

                # Temporal analysis
                temporal_analyses = []
                if timestamp_columns:
                    temporal_analyses = timestamp_analyzer.analyze_all_timestamp_columns(result_df)

                analyze_time = time.time() - analyze_start

            # Store in session state
            st.session_state.result_df = result_df
            st.session_state.stats = stats
            st.session_state.patterns = patterns
            st.session_state.temporal_analyses = temporal_analyses
            st.session_state.timestamp_columns = timestamp_columns

            st.success(f"✅ Analysis completed in {analyze_time:.2f} seconds!")

    except Exception as e:
        st.error(f"Error loading file: {str(e)}")
        return

    # Display results if available
    if 'result_df' in st.session_state:
        show_statistics(
            st.session_state.stats,
            len(st.session_state.timestamp_columns)
        )
        show_patterns(st.session_state.patterns)

        if st.session_state.temporal_analyses:
            show_temporal_analysis(st.session_state.temporal_analyses)

        show_duplicate_data(st.session_state.result_df)
        show_export_options(
            st.session_state.result_df,
            st.session_state.stats,
            st.session_state.patterns,
            st.session_state.temporal_analyses
        )


if __name__ == "__main__":
    main()
