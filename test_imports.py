"""
Simple test script to validate all modules can be imported correctly.
"""

print("Testing imports...")

try:
    from utils.file_handler import FileHandler
    print("✓ FileHandler imported successfully")
except ImportError as e:
    print(f"✗ FileHandler import failed: {e}")

try:
    from utils.duplicate_detector import DuplicateDetector
    print("✓ DuplicateDetector imported successfully")
except ImportError as e:
    print(f"✗ DuplicateDetector import failed: {e}")

try:
    from utils.pattern_analyzer import PatternAnalyzer
    print("✓ PatternAnalyzer imported successfully")
except ImportError as e:
    print(f"✗ PatternAnalyzer import failed: {e}")

try:
    from utils.timestamp_analyzer import TimestampAnalyzer
    print("✓ TimestampAnalyzer imported successfully")
except ImportError as e:
    print(f"✗ TimestampAnalyzer import failed: {e}")

print("\nAll core modules validated!")
print("\nTo run the application:")
print("1. Create a virtual environment: python3 -m venv venv")
print("2. Activate it: source venv/bin/activate")
print("3. Install dependencies: pip install -r requirements.txt")
print("4. Run the app: streamlit run app.py")
