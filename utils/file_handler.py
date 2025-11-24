"""
File handler for uploading and parsing CSV and Excel files.
Handles format detection, encoding issues, and data validation.
"""

import pandas as pd
import io
import chardet
from typing import Tuple, Optional


class FileHandler:
    """Handles file upload, parsing, and validation."""

    MAX_FILE_SIZE_MB = 50
    SUPPORTED_FORMATS = ['.csv', '.xlsx', '.xls']

    @staticmethod
    def detect_encoding(file_bytes: bytes) -> str:
        """
        Detect file encoding using chardet.

        Args:
            file_bytes: Raw file bytes

        Returns:
            Detected encoding string (e.g., 'utf-8', 'latin-1')
        """
        result = chardet.detect(file_bytes)
        encoding = result.get('encoding', 'utf-8')
        # Fallback to utf-8 if detection fails
        return encoding if encoding else 'utf-8'

    @staticmethod
    def detect_csv_delimiter(file_content: str, n_rows: int = 5) -> str:
        """
        Detect CSV delimiter by checking common delimiters.

        Args:
            file_content: String content of the CSV file
            n_rows: Number of rows to analyze

        Returns:
            Detected delimiter character
        """
        common_delimiters = [',', '\t', ';', '|']
        lines = file_content.split('\n')[:n_rows]

        delimiter_counts = {}
        for delimiter in common_delimiters:
            counts = [line.count(delimiter) for line in lines if line.strip()]
            # Check if delimiter appears consistently
            if counts and len(set(counts)) == 1 and counts[0] > 0:
                delimiter_counts[delimiter] = counts[0]

        # Return delimiter with highest consistent count
        if delimiter_counts:
            return max(delimiter_counts, key=delimiter_counts.get)

        # Default to comma
        return ','

    @staticmethod
    def load_csv(uploaded_file) -> Tuple[pd.DataFrame, str]:
        """
        Load CSV file with automatic encoding and delimiter detection.

        Args:
            uploaded_file: Streamlit UploadedFile object

        Returns:
            Tuple of (DataFrame, info_message)
        """
        try:
            # Read raw bytes
            file_bytes = uploaded_file.read()
            uploaded_file.seek(0)  # Reset file pointer

            # Detect encoding
            encoding = FileHandler.detect_encoding(file_bytes)

            # Decode to string for delimiter detection
            try:
                file_content = file_bytes.decode(encoding)
            except (UnicodeDecodeError, AttributeError):
                # Fallback to latin-1 which accepts all byte values
                encoding = 'latin-1'
                file_content = file_bytes.decode(encoding)

            # Detect delimiter
            delimiter = FileHandler.detect_csv_delimiter(file_content)

            # Parse CSV
            df = pd.read_csv(
                io.StringIO(file_content),
                delimiter=delimiter,
                encoding=encoding,
                low_memory=False
            )

            info_msg = f"CSV loaded successfully (encoding: {encoding}, delimiter: '{delimiter}')"
            return df, info_msg

        except Exception as e:
            raise ValueError(f"Error parsing CSV file: {str(e)}")

    @staticmethod
    def load_excel(uploaded_file) -> Tuple[pd.DataFrame, str]:
        """
        Load Excel file (first sheet only for MVP).

        Args:
            uploaded_file: Streamlit UploadedFile object

        Returns:
            Tuple of (DataFrame, info_message)
        """
        try:
            # Read Excel file (first sheet)
            df = pd.read_excel(uploaded_file, sheet_name=0)

            info_msg = "Excel file loaded successfully (first sheet)"
            return df, info_msg

        except Exception as e:
            raise ValueError(f"Error parsing Excel file: {str(e)}")

    @staticmethod
    def validate_dataframe(df: pd.DataFrame) -> Tuple[bool, Optional[str]]:
        """
        Validate that DataFrame meets minimum requirements.

        Args:
            df: Pandas DataFrame to validate

        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check if empty
        if df.empty:
            return False, "File is empty or contains no data"

        # Check minimum rows (header + at least 1 data row)
        if len(df) < 1:
            return False, "File must contain at least one data row"

        # Check for columns
        if len(df.columns) == 0:
            return False, "File contains no columns"

        # Warn if very large
        if len(df) > 500000:
            return False, f"File too large ({len(df):,} rows). Maximum recommended: 500,000 rows"

        return True, None

    @staticmethod
    def load_file(uploaded_file) -> Tuple[pd.DataFrame, str]:
        """
        Main entry point for loading any supported file type.

        Args:
            uploaded_file: Streamlit UploadedFile object

        Returns:
            Tuple of (DataFrame, info_message)

        Raises:
            ValueError: If file format not supported or parsing fails
        """
        # Get file extension
        file_name = uploaded_file.name
        file_ext = '.' + file_name.split('.')[-1].lower()

        # Check file size
        file_size_mb = uploaded_file.size / (1024 * 1024)
        if file_size_mb > FileHandler.MAX_FILE_SIZE_MB:
            raise ValueError(
                f"File size ({file_size_mb:.1f}MB) exceeds maximum allowed "
                f"({FileHandler.MAX_FILE_SIZE_MB}MB)"
            )

        # Check format support
        if file_ext not in FileHandler.SUPPORTED_FORMATS:
            raise ValueError(
                f"Unsupported file format: {file_ext}. "
                f"Supported formats: {', '.join(FileHandler.SUPPORTED_FORMATS)}"
            )

        # Load based on file type
        if file_ext == '.csv':
            df, info_msg = FileHandler.load_csv(uploaded_file)
        elif file_ext in ['.xlsx', '.xls']:
            df, info_msg = FileHandler.load_excel(uploaded_file)
        else:
            raise ValueError(f"Unsupported file format: {file_ext}")

        # Validate DataFrame
        is_valid, error_msg = FileHandler.validate_dataframe(df)
        if not is_valid:
            raise ValueError(error_msg)

        return df, info_msg

    @staticmethod
    def get_dataframe_info(df: pd.DataFrame) -> dict:
        """
        Get basic information about the DataFrame.

        Args:
            df: Pandas DataFrame

        Returns:
            Dictionary with DataFrame statistics
        """
        return {
            'total_rows': len(df),
            'total_columns': len(df.columns),
            'column_names': list(df.columns),
            'memory_usage_mb': df.memory_usage(deep=True).sum() / (1024 * 1024),
            'dtypes': df.dtypes.astype(str).to_dict()
        }
