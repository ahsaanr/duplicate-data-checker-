"""
Timestamp analyzer for detecting temporal patterns in duplicate data.
Automatically detects timestamp columns and analyzes when duplicates were created.
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Tuple
from dateutil import parser as date_parser


class TimestampAnalyzer:
    """Analyzes temporal patterns in duplicate data."""

    # Common timestamp column name patterns
    TIMESTAMP_COLUMN_PATTERNS = [
        'created_at', 'updated_at', 'timestamp', 'date', 'datetime',
        'time', 'created', 'modified', 'inserted_at', 'created_date',
        'updated_date', 'modification_date', 'creation_date', 'date_created',
        'date_modified', 'event_time', 'event_date'
    ]

    # Temporal pattern categories (in seconds)
    TEMPORAL_CATEGORIES = {
        'immediate': (0, 1),           # < 1 second
        'quick': (1, 60),              # 1-60 seconds
        'same_minute': (60, 300),      # 1-5 minutes
        'same_hour': (300, 3600),      # 5-60 minutes
        'same_day': (3600, 86400),     # 1-24 hours
        'scattered': (86400, float('inf'))  # > 24 hours
    }

    def __init__(self, df: pd.DataFrame):
        """
        Initialize timestamp analyzer.

        Args:
            df: Original DataFrame
        """
        self.df = df
        self.timestamp_columns = []

    def detect_timestamp_columns(self) -> List[str]:
        """
        Automatically detect timestamp columns in the DataFrame.

        Returns:
            List of detected timestamp column names
        """
        timestamp_cols = []

        for col in self.df.columns:
            # Check column name
            col_lower = col.lower()
            if any(pattern in col_lower for pattern in self.TIMESTAMP_COLUMN_PATTERNS):
                # Try to parse as datetime
                if self._is_parseable_as_datetime(self.df[col]):
                    timestamp_cols.append(col)
            # Check data type
            elif pd.api.types.is_datetime64_any_dtype(self.df[col]):
                timestamp_cols.append(col)

        self.timestamp_columns = timestamp_cols
        return timestamp_cols

    def _is_parseable_as_datetime(self, series: pd.Series, sample_size: int = 100) -> bool:
        """
        Check if a series can be parsed as datetime.

        Args:
            series: Pandas Series to check
            sample_size: Number of samples to test

        Returns:
            True if series appears to be datetime
        """
        # Skip if already datetime
        if pd.api.types.is_datetime64_any_dtype(series):
            return True

        # Sample non-null values
        non_null = series.dropna()
        if len(non_null) == 0:
            return False

        sample = non_null.head(sample_size)

        # Try parsing sample
        parsed_count = 0
        for value in sample:
            try:
                # Try pandas datetime parsing first (faster)
                pd.to_datetime(value)
                parsed_count += 1
            except:
                # Try dateutil parser (more flexible)
                try:
                    date_parser.parse(str(value))
                    parsed_count += 1
                except:
                    pass

        # If >80% of samples parse successfully, consider it a datetime column
        return (parsed_count / len(sample)) > 0.8

    def parse_timestamp_column(self, column_name: str) -> pd.Series:
        """
        Parse a column as datetime, handling various formats.

        Args:
            column_name: Name of column to parse

        Returns:
            Pandas Series with datetime values
        """
        col = self.df[column_name]

        # If already datetime, return as-is
        if pd.api.types.is_datetime64_any_dtype(col):
            return col

        # Try standard parsing first
        try:
            return pd.to_datetime(col, errors='coerce')
        except:
            pass

        # Try with dateutil parser (slower but more flexible)
        def safe_parse(val):
            try:
                return date_parser.parse(str(val))
            except:
                return pd.NaT

        return col.apply(safe_parse)

    def analyze_temporal_patterns(self, result_df: pd.DataFrame,
                                  timestamp_column: str) -> Dict:
        """
        Analyze temporal patterns for duplicates in a timestamp column.

        Args:
            result_df: DataFrame with duplicate detection results
            timestamp_column: Name of timestamp column to analyze

        Returns:
            Dictionary with temporal pattern analysis
        """
        # Parse timestamp column
        timestamps = self.parse_timestamp_column(timestamp_column)

        # Add to result dataframe
        result_with_time = result_df.copy()
        result_with_time['_timestamp'] = timestamps

        # Filter to only duplicates with valid timestamps
        duplicates_with_time = result_with_time[
            result_with_time['is_duplicate'] &
            result_with_time['_timestamp'].notna()
        ].copy()

        if len(duplicates_with_time) == 0:
            return self._empty_temporal_analysis(timestamp_column)

        # Calculate time gaps within each duplicate group
        time_gaps = []
        temporal_distribution = {cat: 0 for cat in self.TEMPORAL_CATEGORIES.keys()}
        example_groups = []

        for group_id in duplicates_with_time['duplicate_group_id'].dropna().unique():
            group = duplicates_with_time[
                duplicates_with_time['duplicate_group_id'] == group_id
            ].sort_values('_timestamp')

            if len(group) < 2:
                continue

            # Calculate time gaps from first occurrence
            first_time = group['_timestamp'].iloc[0]
            group_gaps = []

            for idx, row in group.iterrows():
                if row['_timestamp'] == first_time:
                    gap_seconds = 0
                else:
                    gap = row['_timestamp'] - first_time
                    gap_seconds = gap.total_seconds()

                group_gaps.append(gap_seconds)
                time_gaps.append(gap_seconds)

                # Categorize
                category = self._categorize_time_gap(gap_seconds)
                temporal_distribution[category] += 1

            # Store example group (first few groups for display)
            if len(example_groups) < 3:
                group_with_gaps = group.copy()
                group_with_gaps['time_gap_seconds'] = group_gaps
                example_groups.append({
                    'group_id': group_id,
                    'data': group_with_gaps,
                    'category': self._categorize_time_gap(max(group_gaps))
                })

        # Calculate statistics
        time_gaps = [g for g in time_gaps if g > 0]  # Exclude original (0 gap)

        stats = {
            'average_gap_seconds': np.mean(time_gaps) if time_gaps else 0,
            'median_gap_seconds': np.median(time_gaps) if time_gaps else 0,
            'min_gap_seconds': min(time_gaps) if time_gaps else 0,
            'max_gap_seconds': max(time_gaps) if time_gaps else 0,
            'mode_gap_seconds': self._calculate_mode(time_gaps) if time_gaps else 0
        }

        # Calculate percentages for distribution
        total_analyzed = sum(temporal_distribution.values())
        temporal_percentages = {
            cat: (count / total_analyzed * 100) if total_analyzed > 0 else 0
            for cat, count in temporal_distribution.items()
        }

        # Determine key finding
        dominant_pattern = max(temporal_distribution, key=temporal_distribution.get)
        key_finding = self._generate_key_finding(
            dominant_pattern,
            temporal_percentages[dominant_pattern]
        )

        # Generate insights
        insights = self._generate_temporal_insights(
            temporal_distribution,
            temporal_percentages,
            stats
        )

        return {
            'timestamp_column': timestamp_column,
            'analyzed_count': len(duplicates_with_time),
            'temporal_distribution': temporal_distribution,
            'temporal_percentages': temporal_percentages,
            'statistics': stats,
            'key_finding': key_finding,
            'insights': insights,
            'example_groups': example_groups,
            'recommendations': self._generate_recommendations(temporal_distribution, stats)
        }

    def _categorize_time_gap(self, gap_seconds: float) -> str:
        """
        Categorize a time gap into temporal pattern.

        Args:
            gap_seconds: Time gap in seconds

        Returns:
            Category name
        """
        for category, (min_sec, max_sec) in self.TEMPORAL_CATEGORIES.items():
            if min_sec <= gap_seconds < max_sec:
                return category
        return 'scattered'

    def _calculate_mode(self, values: List[float], tolerance: float = 1.0) -> float:
        """
        Calculate mode with tolerance for floating point values.

        Args:
            values: List of values
            tolerance: Tolerance for grouping similar values

        Returns:
            Mode value
        """
        if not values:
            return 0

        # Round to tolerance
        rounded = [round(v / tolerance) * tolerance for v in values]
        from collections import Counter
        counter = Counter(rounded)
        return counter.most_common(1)[0][0]

    def _generate_key_finding(self, dominant_pattern: str, percentage: float) -> str:
        """
        Generate key finding text.

        Args:
            dominant_pattern: Most common temporal pattern
            percentage: Percentage of this pattern

        Returns:
            Key finding description
        """
        pattern_descriptions = {
            'immediate': f'{percentage:.1f}% of duplicates created within 1 second',
            'quick': f'{percentage:.1f}% of duplicates created within 1 minute',
            'same_minute': f'{percentage:.1f}% of duplicates created within same minute',
            'same_hour': f'{percentage:.1f}% of duplicates created within same hour',
            'same_day': f'{percentage:.1f}% of duplicates created within same day',
            'scattered': f'{percentage:.1f}% of duplicates scattered across time'
        }

        return pattern_descriptions.get(dominant_pattern, 'No clear temporal pattern detected')

    def _generate_temporal_insights(self, distribution: Dict,
                                    percentages: Dict, stats: Dict) -> Dict:
        """
        Generate insights based on temporal patterns.

        Args:
            distribution: Count distribution
            percentages: Percentage distribution
            stats: Time gap statistics

        Returns:
            Dictionary of insights
        """
        insights = {}

        # Immediate duplicates insight
        if percentages['immediate'] > 30:
            insights['immediate'] = {
                'severity': 'HIGH',
                'description': (
                    'High percentage of duplicates created within 1 second suggests '
                    'API double-submission, race conditions, or form submission issues'
                ),
                'likely_causes': [
                    'Double-click form submission',
                    'API retry logic without idempotency',
                    'Race condition in concurrent processing',
                    'Multiple API calls triggered simultaneously'
                ]
            }

        # Regular interval pattern
        if stats['mode_gap_seconds'] > 0:
            mode_hours = stats['mode_gap_seconds'] / 3600
            if 23 <= mode_hours <= 25:  # ~24 hours
                insights['regular_interval'] = {
                    'severity': 'HIGH',
                    'description': (
                        f'Duplicates appear at regular ~24-hour intervals, '
                        f'suggesting scheduled job running incorrectly'
                    ),
                    'likely_causes': [
                        'Daily batch job executing multiple times',
                        'Scheduler configuration error',
                        'Failed job cleanup allowing re-execution'
                    ]
                }
            elif 0.9 <= mode_hours <= 1.1:  # ~1 hour
                insights['regular_interval'] = {
                    'severity': 'MEDIUM',
                    'description': (
                        f'Duplicates appear at regular ~1-hour intervals, '
                        f'suggesting hourly job issue'
                    ),
                    'likely_causes': [
                        'Hourly scheduled task running multiple times',
                        'Cron job misconfiguration'
                    ]
                }

        # Same day pattern
        if percentages['same_day'] > 40:
            insights['same_day'] = {
                'severity': 'MEDIUM',
                'description': (
                    'Many duplicates created on same day but different times, '
                    'suggesting daily batch processing issues'
                ),
                'likely_causes': [
                    'Daily import running multiple times',
                    'Manual data entry with duplicates',
                    'Batch processing without deduplication'
                ]
            }

        return insights

    def _generate_recommendations(self, distribution: Dict, stats: Dict) -> List[str]:
        """
        Generate recommendations based on temporal patterns.

        Args:
            distribution: Pattern distribution
            stats: Time gap statistics

        Returns:
            List of recommendations
        """
        recommendations = []

        total = sum(distribution.values())
        if total == 0:
            return recommendations

        immediate_pct = distribution['immediate'] / total * 100

        if immediate_pct > 30:
            recommendations.append(
                'Add request deduplication with idempotency keys for API endpoints'
            )
            recommendations.append(
                'Implement form submission debouncing (prevent double-clicks)'
            )
            recommendations.append(
                'Review concurrent request handling and race condition protections'
            )

        if distribution['same_hour'] + distribution['same_day'] > total * 0.3:
            recommendations.append(
                'Review scheduled job logic and ensure jobs check for existing data'
            )
            recommendations.append(
                'Add transaction logging to track duplicate insertion sources'
            )

        if distribution['scattered'] > total * 0.5:
            recommendations.append(
                'Implement unique constraints at database level'
            )
            recommendations.append(
                'Add data validation before insertion'
            )

        return recommendations

    def _empty_temporal_analysis(self, timestamp_column: str) -> Dict:
        """
        Return empty analysis when no temporal data available.

        Args:
            timestamp_column: Name of timestamp column

        Returns:
            Empty analysis dictionary
        """
        return {
            'timestamp_column': timestamp_column,
            'analyzed_count': 0,
            'temporal_distribution': {cat: 0 for cat in self.TEMPORAL_CATEGORIES.keys()},
            'temporal_percentages': {cat: 0 for cat in self.TEMPORAL_CATEGORIES.keys()},
            'statistics': {
                'average_gap_seconds': 0,
                'median_gap_seconds': 0,
                'min_gap_seconds': 0,
                'max_gap_seconds': 0,
                'mode_gap_seconds': 0
            },
            'key_finding': 'No temporal data available for analysis',
            'insights': {},
            'example_groups': [],
            'recommendations': []
        }

    def analyze_all_timestamp_columns(self, result_df: pd.DataFrame) -> List[Dict]:
        """
        Analyze all detected timestamp columns.

        Args:
            result_df: DataFrame with duplicate detection results

        Returns:
            List of temporal analyses for each timestamp column
        """
        if not self.timestamp_columns:
            self.detect_timestamp_columns()

        analyses = []
        for col in self.timestamp_columns:
            analysis = self.analyze_temporal_patterns(result_df, col)
            analyses.append(analysis)

        return analyses
