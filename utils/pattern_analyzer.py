"""
Pattern analyzer for detecting and categorizing duplicate patterns.
Identifies exact duplicates, near-duplicates (formatting), and partial duplicates.
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Tuple


class PatternAnalyzer:
    """Analyzes patterns in duplicate data."""

    def __init__(self, df: pd.DataFrame, selected_columns: List[str],
                 duplicate_detector):
        """
        Initialize pattern analyzer.

        Args:
            df: Original DataFrame
            selected_columns: Columns used for duplicate detection
            duplicate_detector: DuplicateDetector instance with results
        """
        self.df = df
        self.selected_columns = selected_columns
        self.detector = duplicate_detector

    def analyze_exact_duplicates(self, result_df: pd.DataFrame) -> Dict:
        """
        Analyze Pattern 1: Exact duplicates.
        Completely identical records across all selected columns.

        Args:
            result_df: DataFrame with duplicate detection results

        Returns:
            Dictionary with pattern analysis
        """
        # All duplicates are exact duplicates in the transformed space
        exact_duplicates = result_df[result_df['is_duplicate']].copy()

        count = len(exact_duplicates)
        percentage = (count / len(result_df) * 100) if len(result_df) > 0 else 0

        # Get example groups
        examples = self.detector.get_example_groups(result_df, n_groups=2, max_rows_per_group=3)

        return {
            'pattern_name': 'Exact Duplicates',
            'count': count,
            'percentage': percentage,
            'percentage_of_duplicates': (
                (count / result_df['is_duplicate'].sum() * 100)
                if result_df['is_duplicate'].sum() > 0 else 0
            ),
            'severity': self._calculate_severity(percentage),
            'description': 'Completely identical records across all selected columns',
            'root_cause': (
                'Likely caused by accidental re-import, double-submission, '
                'or system error during data processing'
            ),
            'examples': examples,
            'recommendation': (
                'Review import processes, add deduplication checks, '
                'implement idempotency keys for data insertion'
            )
        }

    def analyze_formatting_duplicates(self, result_df: pd.DataFrame) -> Dict:
        """
        Analyze Pattern 2: Near-duplicates (formatting issues).
        Records that differ only by case or whitespace.

        Args:
            result_df: DataFrame with duplicate detection results

        Returns:
            Dictionary with pattern analysis
        """
        # Compare with and without transformations
        comparison = self.detector.compare_with_without_transformations()

        count = comparison['additional_from_formatting']
        percentage = (count / len(result_df) * 100) if len(result_df) > 0 else 0

        # Find examples where formatting causes duplicates
        examples = self._find_formatting_examples(result_df)

        return {
            'pattern_name': 'Near-Duplicates (Formatting Issues)',
            'count': count,
            'percentage': percentage,
            'percentage_of_duplicates': comparison['formatting_issue_percentage'],
            'severity': self._calculate_severity(percentage),
            'description': 'Records differ only by case or whitespace',
            'root_cause': (
                'Data entry inconsistency, lack of input validation, '
                'or data imported from multiple sources with different formatting'
            ),
            'examples': examples,
            'recommendation': (
                'Add input validation and auto-trimming on data entry forms, '
                'implement data cleaning in ETL pipeline'
            ),
            'stats': comparison
        }

    def analyze_partial_duplicates(self, result_df: pd.DataFrame) -> Dict:
        """
        Analyze Pattern 3: Partial duplicates.
        Records that duplicate on subset of selected columns.

        Args:
            result_df: DataFrame with duplicate detection results

        Returns:
            Dictionary with pattern analysis
        """
        if len(self.selected_columns) < 2:
            return {
                'pattern_name': 'Partial Duplicates (Subset Matching)',
                'count': 0,
                'percentage': 0,
                'severity': 'LOW',
                'description': 'Not applicable with single column selection',
                'examples': []
            }

        # Get column-level duplication rates
        column_stats = self.detector.get_column_duplicate_rates(result_df)

        # Find columns with higher duplication than the combined check
        overall_dup_rate = result_df['is_duplicate'].sum() / len(result_df) * 100
        high_dup_columns = column_stats[
            column_stats['duplicate_percentage'] > overall_dup_rate
        ]

        # Estimate partial duplicates (columns that match individually but not together)
        partial_count = 0
        if len(high_dup_columns) > 0:
            # Use highest column duplicate rate as proxy
            partial_count = int(high_dup_columns.iloc[0]['duplicate_count'] -
                              result_df['is_duplicate'].sum())
            partial_count = max(0, partial_count)  # Ensure non-negative

        percentage = (partial_count / len(result_df) * 100) if len(result_df) > 0 else 0

        # Find examples
        examples = self._find_partial_duplicate_examples(result_df, column_stats)

        return {
            'pattern_name': 'Partial Duplicates (Subset Matching)',
            'count': partial_count,
            'percentage': percentage,
            'percentage_of_duplicates': (
                (partial_count / result_df['is_duplicate'].sum() * 100)
                if result_df['is_duplicate'].sum() > 0 else 0
            ),
            'severity': self._calculate_severity(percentage),
            'description': (
                'Records duplicate on subset of selected columns. '
                f'High duplication column: {high_dup_columns.iloc[0]["column"] if len(high_dup_columns) > 0 else "N/A"}'
            ),
            'root_cause': (
                'Shared accounts, test data, or business rule issue where '
                'certain fields are legitimately shared across records'
            ),
            'examples': examples,
            'recommendation': (
                'Review business rules for data entry, check for shared accounts or test data, '
                'consider whether certain field combinations should be unique'
            ),
            'column_stats': column_stats.to_dict('records')
        }

    def _calculate_severity(self, percentage: float) -> str:
        """
        Calculate severity level based on percentage.

        Args:
            percentage: Percentage value

        Returns:
            Severity level: HIGH, MEDIUM, or LOW
        """
        if percentage >= 15:
            return 'HIGH'
        elif percentage >= 5:
            return 'MEDIUM'
        else:
            return 'LOW'

    def _find_formatting_examples(self, result_df: pd.DataFrame,
                                  n_examples: int = 2) -> List[Dict]:
        """
        Find examples where formatting causes duplicates.

        Args:
            result_df: DataFrame with duplicate detection results
            n_examples: Number of examples to find

        Returns:
            List of example dictionaries
        """
        examples = []

        # Check for case differences
        for col in self.selected_columns:
            if col not in self.df.columns:
                continue

            # Find groups where original values differ in case or whitespace
            duplicates = result_df[result_df['is_duplicate']].copy()

            if len(duplicates) == 0:
                continue

            for group_id in duplicates['duplicate_group_id'].dropna().unique()[:n_examples]:
                group = duplicates[duplicates['duplicate_group_id'] == group_id]

                if len(group) < 2:
                    continue

                # Check if values differ in the original data
                original_values = self.df.loc[group.index, col].astype(str)

                if len(original_values.unique()) > 1:
                    # Found a formatting difference
                    example_rows = group.head(2)
                    examples.append({
                        'group_id': group_id,
                        'column': col,
                        'rows': example_rows.index.tolist(),
                        'values': original_values.head(2).tolist(),
                        'dataframe': example_rows[self.selected_columns]
                    })

                    if len(examples) >= n_examples:
                        break

            if len(examples) >= n_examples:
                break

        return examples

    def _find_partial_duplicate_examples(self, result_df: pd.DataFrame,
                                        column_stats: pd.DataFrame,
                                        n_examples: int = 1) -> List[Dict]:
        """
        Find examples of partial duplicates.

        Args:
            result_df: DataFrame with duplicate detection results
            column_stats: Column duplication statistics
            n_examples: Number of examples to find

        Returns:
            List of example dictionaries
        """
        if len(column_stats) == 0:
            return []

        examples = []

        # Use the column with highest duplication rate
        top_column = column_stats.iloc[0]['column']

        # Find values that appear multiple times in this column
        value_counts = self.detector.df_transformed[top_column].value_counts()
        frequent_values = value_counts[value_counts > 1].head(n_examples)

        for value, count in frequent_values.items():
            # Get rows with this value
            matching_rows = self.detector.df_transformed[
                self.detector.df_transformed[top_column] == value
            ].head(3)

            if len(matching_rows) > 1:
                examples.append({
                    'column': top_column,
                    'value': value,
                    'count': count,
                    'rows': matching_rows.index.tolist(),
                    'dataframe': self.df.loc[matching_rows.index, self.selected_columns]
                })

        return examples

    def analyze_all_patterns(self, result_df: pd.DataFrame) -> List[Dict]:
        """
        Analyze all patterns and return results.

        Args:
            result_df: DataFrame with duplicate detection results

        Returns:
            List of pattern analysis dictionaries
        """
        patterns = []

        # Pattern 1: Exact duplicates
        patterns.append(self.analyze_exact_duplicates(result_df))

        # Pattern 2: Formatting issues
        patterns.append(self.analyze_formatting_duplicates(result_df))

        # Pattern 3: Partial duplicates
        patterns.append(self.analyze_partial_duplicates(result_df))

        return patterns
