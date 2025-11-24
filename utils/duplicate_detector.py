"""
Core duplicate detection engine.
Handles duplicate identification with various options (case sensitivity, whitespace).
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Tuple


class DuplicateDetector:
    """Detects and analyzes duplicate records in DataFrames."""

    def __init__(self, df: pd.DataFrame, selected_columns: List[str],
                 ignore_case: bool = True, trim_whitespace: bool = True):
        """
        Initialize duplicate detector.

        Args:
            df: Input DataFrame
            selected_columns: Columns to check for duplicates
            ignore_case: Whether to ignore case differences
            trim_whitespace: Whether to trim leading/trailing whitespace
        """
        self.df = df.copy()
        self.selected_columns = selected_columns
        self.ignore_case = ignore_case
        self.trim_whitespace = trim_whitespace

        # Will be populated by detect_duplicates()
        self.df_transformed = None
        self.duplicate_mask = None
        self.duplicate_groups = None

    def _transform_data(self) -> pd.DataFrame:
        """
        Apply transformations (case, whitespace) to selected columns.

        Returns:
            Transformed DataFrame
        """
        df_transformed = self.df.copy()

        for col in self.selected_columns:
            if col in df_transformed.columns:
                # Convert to string
                df_transformed[col] = df_transformed[col].astype(str)

                # Apply transformations
                if self.trim_whitespace:
                    df_transformed[col] = df_transformed[col].str.strip()

                if self.ignore_case:
                    df_transformed[col] = df_transformed[col].str.lower()

        return df_transformed

    def detect_duplicates(self) -> pd.DataFrame:
        """
        Detect duplicate records based on selected columns.

        Returns:
            DataFrame with duplicate analysis results
        """
        # Transform data
        self.df_transformed = self._transform_data()

        # Detect duplicates (all occurrences including first)
        self.duplicate_mask = self.df_transformed.duplicated(
            subset=self.selected_columns,
            keep=False
        )

        # Add duplicate info to original DataFrame
        result_df = self.df.copy()
        result_df['is_duplicate'] = self.duplicate_mask

        # Create group IDs for duplicate sets
        result_df['duplicate_group_id'] = None

        if self.duplicate_mask.any():
            # Group duplicates together
            duplicates_only = self.df_transformed[self.duplicate_mask]

            # Create hash for grouping
            group_hash = duplicates_only[self.selected_columns].apply(
                lambda row: hash(tuple(row)), axis=1
            )

            # Assign group IDs
            _, group_ids = np.unique(group_hash, return_inverse=True)
            result_df.loc[self.duplicate_mask, 'duplicate_group_id'] = group_ids + 1

        # Mark first occurrence in each group
        result_df['is_original'] = False
        if self.duplicate_mask.any():
            first_occurrences = self.df_transformed.drop_duplicates(
                subset=self.selected_columns,
                keep='first'
            ).index
            result_df.loc[first_occurrences, 'is_original'] = True

        # Count duplicates per group
        if result_df['duplicate_group_id'].notna().any():
            group_counts = result_df[result_df['is_duplicate']].groupby(
                'duplicate_group_id'
            ).size()
            result_df['duplicate_count'] = result_df['duplicate_group_id'].map(group_counts)
        else:
            result_df['duplicate_count'] = 0

        return result_df

    def get_statistics(self, result_df: pd.DataFrame) -> Dict:
        """
        Calculate core statistics about duplicates.

        Args:
            result_df: DataFrame with duplicate detection results

        Returns:
            Dictionary of statistics
        """
        total_rows = len(result_df)
        duplicate_rows = result_df['is_duplicate'].sum()
        unique_rows = total_rows - duplicate_rows

        # Count duplicate groups
        duplicate_groups = result_df['duplicate_group_id'].nunique()
        if pd.isna(duplicate_groups) or duplicate_groups == 0:
            duplicate_groups = 0

        # Calculate redundancy (excess copies)
        # Redundancy = total duplicates - one original per group
        redundancy = duplicate_rows - duplicate_groups if duplicate_groups > 0 else 0

        # Percentages
        duplicate_percentage = (duplicate_rows / total_rows * 100) if total_rows > 0 else 0
        unique_percentage = (unique_rows / total_rows * 100) if total_rows > 0 else 0
        redundancy_percentage = (redundancy / total_rows * 100) if total_rows > 0 else 0

        return {
            'total_rows': total_rows,
            'unique_rows': unique_rows,
            'unique_percentage': unique_percentage,
            'duplicate_rows': duplicate_rows,
            'duplicate_percentage': duplicate_percentage,
            'duplicate_groups': duplicate_groups,
            'redundancy': redundancy,
            'redundancy_percentage': redundancy_percentage
        }

    def get_duplicate_groups(self, result_df: pd.DataFrame, limit: int = 1000) -> pd.DataFrame:
        """
        Get all duplicate records organized by group.

        Args:
            result_df: DataFrame with duplicate detection results
            limit: Maximum number of rows to return

        Returns:
            DataFrame with only duplicate rows, sorted by group
        """
        duplicates = result_df[result_df['is_duplicate']].copy()

        if len(duplicates) == 0:
            return pd.DataFrame()

        # Sort by group ID and mark originals first
        duplicates = duplicates.sort_values(
            by=['duplicate_group_id', 'is_original'],
            ascending=[True, False]
        )

        # Limit results
        if len(duplicates) > limit:
            duplicates = duplicates.head(limit)

        return duplicates

    def compare_with_without_transformations(self) -> Dict:
        """
        Compare duplicate counts with and without transformations.
        Useful for detecting formatting issues.

        Returns:
            Dictionary with comparison statistics
        """
        # Count duplicates without transformations
        strict_duplicates = self.df.duplicated(
            subset=self.selected_columns,
            keep=False
        ).sum()

        # Count duplicates with transformations
        transformed_duplicates = self.duplicate_mask.sum() if self.duplicate_mask is not None else 0

        # Additional duplicates found due to transformations
        additional_duplicates = transformed_duplicates - strict_duplicates

        return {
            'strict_duplicates': strict_duplicates,
            'transformed_duplicates': transformed_duplicates,
            'additional_from_formatting': additional_duplicates,
            'formatting_issue_percentage': (
                (additional_duplicates / transformed_duplicates * 100)
                if transformed_duplicates > 0 else 0
            )
        }

    def get_column_duplicate_rates(self, result_df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate duplication rate for each individual column.
        Helps identify which columns contribute most to duplicates.

        Args:
            result_df: DataFrame with duplicate detection results

        Returns:
            DataFrame with column duplication statistics
        """
        column_stats = []

        for col in self.selected_columns:
            if col in self.df_transformed.columns:
                # Count duplicates for this column only
                col_duplicates = self.df_transformed.duplicated(
                    subset=[col],
                    keep=False
                ).sum()

                col_unique = self.df_transformed[col].nunique()

                column_stats.append({
                    'column': col,
                    'duplicate_count': col_duplicates,
                    'unique_values': col_unique,
                    'duplicate_percentage': (col_duplicates / len(self.df) * 100)
                })

        return pd.DataFrame(column_stats).sort_values(
            'duplicate_percentage',
            ascending=False
        )

    def get_example_groups(self, result_df: pd.DataFrame, n_groups: int = 3,
                          max_rows_per_group: int = 5) -> List[pd.DataFrame]:
        """
        Get example duplicate groups for display.

        Args:
            result_df: DataFrame with duplicate detection results
            n_groups: Number of example groups to return
            max_rows_per_group: Maximum rows per group

        Returns:
            List of DataFrames, each representing one duplicate group
        """
        if result_df['duplicate_group_id'].isna().all():
            return []

        # Get unique group IDs
        group_ids = result_df[result_df['is_duplicate']]['duplicate_group_id'].unique()

        examples = []
        for group_id in group_ids[:n_groups]:
            group = result_df[result_df['duplicate_group_id'] == group_id].copy()

            # Limit rows per group
            if len(group) > max_rows_per_group:
                group = group.head(max_rows_per_group)

            examples.append(group)

        return examples
