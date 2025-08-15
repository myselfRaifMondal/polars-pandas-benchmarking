# Configuration for Polars vs Pandas Benchmarking Project

"""
Configuration settings for the benchmarking framework.
Modify these values to customize benchmark behavior.
"""

import os
from pathlib import Path

# =============================================================================
# PROJECT PATHS
# =============================================================================

# Project root directory
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
RESULTS_DIR = PROJECT_ROOT / "results"
GENERATED_DATA_DIR = DATA_DIR / "generated"
SAMPLE_DATA_DIR = DATA_DIR / "sample"
BENCHMARK_RESULTS_DIR = RESULTS_DIR / "benchmarks"
REPORTS_DIR = RESULTS_DIR / "reports"

# Ensure directories exist
for directory in [DATA_DIR, RESULTS_DIR, GENERATED_DATA_DIR, SAMPLE_DATA_DIR, 
                  BENCHMARK_RESULTS_DIR, REPORTS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# =============================================================================
# DATASET CONFIGURATION
# =============================================================================

# Default dataset sizes for benchmarking
DEFAULT_DATASET_SIZES = [
    10_000,      # Small dataset
    50_000,      # Medium dataset  
    100_000,     # Large dataset
    500_000,     # Extra large dataset
    # 1_000_000, # Uncomment for very large benchmarks (requires significant RAM)
]

# Number of categories for categorical data
DEFAULT_CATEGORY_COUNTS = [10, 20, 50, 100]

# Date range for synthetic date columns (years)
DATE_RANGE_YEARS = 4

# Text length range for string columns
TEXT_LENGTH_RANGE = (10, 100)

# Percentage of null values to introduce
NULL_PERCENTAGE = 0.05

# Random seed for reproducible results
RANDOM_SEED = 42

# =============================================================================
# BENCHMARK CONFIGURATION
# =============================================================================

# Operations to benchmark by default
DEFAULT_OPERATIONS = [
    'filtering',
    'complex_filtering', 
    'aggregation',
    'groupby_multiple',
    'sorting',
    'string_operations',
    'null_handling',
    'memory_efficiency'
]

# Number of iterations for statistical reliability
DEFAULT_ITERATIONS = 3

# Include lazy evaluation benchmarks (Polars only)
INCLUDE_LAZY_EVALUATION = True

# Enable memory profiling
ENABLE_MEMORY_PROFILING = True

# Warm-up iterations (not counted in results)
WARMUP_ITERATIONS = 1

# =============================================================================
# PERFORMANCE SETTINGS  
# =============================================================================

# Maximum memory usage before warning (MB)
MAX_MEMORY_MB = 8192  # 8GB

# CPU usage monitoring interval (seconds)
CPU_MONITOR_INTERVAL = 0.1

# Timeout for individual benchmark operations (seconds)
OPERATION_TIMEOUT = 300  # 5 minutes

# =============================================================================
# OUTPUT SETTINGS
# =============================================================================

# Default output formats
DEFAULT_OUTPUT_FORMATS = ['csv', 'json']

# Save raw benchmark results
SAVE_RAW_RESULTS = True

# Generate performance reports
GENERATE_REPORTS = True

# Generate visualizations
GENERATE_PLOTS = True

# Verbose output during benchmarking
VERBOSE_OUTPUT = True

# Results filename patterns
RESULTS_FILENAME_PATTERN = "benchmark_results_{timestamp}.{format}"
REPORT_FILENAME_PATTERN = "performance_report_{timestamp}.{format}"

# =============================================================================
# POLARS CONFIGURATION
# =============================================================================

# Polars streaming chunk size
POLARS_STREAMING_CHUNK_SIZE = 10_000

# Enable Polars query optimization
POLARS_ENABLE_OPTIMIZATION = True

# =============================================================================
# VISUALIZATION SETTINGS
# =============================================================================

# Default plot style
PLOT_STYLE = 'seaborn-v0_8'

# Figure size for plots (width, height)
FIGURE_SIZE = (12, 8)

# DPI for saved figures
FIGURE_DPI = 300

# Color palette
COLOR_PALETTE = 'husl'

# =============================================================================
# VALIDATION SETTINGS
# =============================================================================

# Minimum speedup to report as "significant"
SIGNIFICANT_SPEEDUP_THRESHOLD = 1.5

# Memory efficiency threshold (percentage improvement)
MEMORY_EFFICIENCY_THRESHOLD = 10.0

# Confidence level for statistical tests
CONFIDENCE_LEVEL = 0.95

# =============================================================================
# SYSTEM REQUIREMENTS
# =============================================================================

# Minimum Python version
MIN_PYTHON_VERSION = (3, 8)

# Required packages for core functionality
REQUIRED_PACKAGES = [
    'pandas>=2.0.0',
    'numpy>=1.24.0',
    'psutil>=5.9.0'
]

# Optional packages for enhanced features  
OPTIONAL_PACKAGES = [
    'polars[all]>=1.0.0',
    'matplotlib>=3.7.0',
    'seaborn>=0.12.0',
    'jupyter>=1.0.0'
]

# =============================================================================
# LOGGING CONFIGURATION
# =============================================================================

# Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
LOG_LEVEL = 'INFO'

# Log format
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

# Log file path
LOG_FILE = RESULTS_DIR / 'benchmark.log'

# =============================================================================
# ADVANCED SETTINGS
# =============================================================================

# Enable garbage collection between benchmarks
FORCE_GC_BETWEEN_TESTS = True

# CPU affinity for benchmark process (None for no restriction)
CPU_AFFINITY = None

# Memory limit for benchmark process (MB, None for no limit)
MEMORY_LIMIT_MB = None

# Use multiple processes for parallel benchmarking
ENABLE_MULTIPROCESSING = False

# Number of parallel processes (None for auto-detect)
NUM_PROCESSES = None

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def get_timestamp():
    """Get current timestamp for filename generation."""
    from datetime import datetime
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def validate_config():
    """Validate configuration settings."""
    import sys
    
    # Check Python version
    if sys.version_info < MIN_PYTHON_VERSION:
        raise RuntimeError(f"Python {MIN_PYTHON_VERSION[0]}.{MIN_PYTHON_VERSION[1]}+ required")
    
    # Check memory limits
    import psutil
    available_memory_gb = psutil.virtual_memory().total / (1024**3)
    
    if MAX_MEMORY_MB > available_memory_gb * 1024:
        print(f"Warning: MAX_MEMORY_MB ({MAX_MEMORY_MB}) exceeds available RAM ({available_memory_gb:.1f}GB)")
    
    return True

def print_config():
    """Print current configuration settings."""
    print("=" * 60)
    print("BENCHMARK CONFIGURATION")
    print("=" * 60)
    print(f"Dataset sizes: {DEFAULT_DATASET_SIZES}")
    print(f"Operations: {len(DEFAULT_OPERATIONS)} operations")  
    print(f"Iterations: {DEFAULT_ITERATIONS}")
    print(f"Memory profiling: {ENABLE_MEMORY_PROFILING}")
    print(f"Lazy evaluation: {INCLUDE_LAZY_EVALUATION}")
    print(f"Output formats: {DEFAULT_OUTPUT_FORMATS}")
    print(f"Results directory: {RESULTS_DIR}")
    print("=" * 60)

# =============================================================================
# CONFIGURATION VALIDATION
# =============================================================================

if __name__ == "__main__":
    try:
        validate_config()
        print_config()
        print("✅ Configuration is valid!")
    except Exception as e:
        print(f"❌ Configuration error: {e}")
