"""
Polars vs Pandas Benchmarking Package

This package provides a comprehensive benchmarking framework for comparing
Polars and Pandas performance across various data processing operations.

Author: Polars vs Pandas Benchmarking Project
Date: August 2025
"""

__version__ = "1.0.0"
__author__ = "Polars vs Pandas Benchmarking Project"
__email__ = "benchmarking@example.com"

# Import main classes for easy access
try:
    from .benchmark_runner import ComprehensiveBenchmarkRunner
    from .data_generator import SyntheticDataGenerator, generate_synthetic_dataset
    from .memory_profiler import MemoryProfiler, DetailedMemoryProfiler
    from .pandas_examples import PandasBenchmarks
    
    # Try to import Polars benchmarks
    try:
        from .polars_examples import PolarsBenchmarks
        POLARS_AVAILABLE = True
    except ImportError:
        POLARS_AVAILABLE = False
        PolarsBenchmarks = None
    
    from .benchmark_utils import (
        format_time, format_memory, calculate_speedup, 
        calculate_memory_efficiency, get_system_info
    )
    
except ImportError as e:
    # Handle case where package is being imported before dependencies are installed
    print(f"Warning: Some imports failed: {e}")
    print("Please ensure all dependencies are installed: pip install -r requirements.txt")

# Package metadata
__all__ = [
    'ComprehensiveBenchmarkRunner',
    'SyntheticDataGenerator', 
    'generate_synthetic_dataset',
    'MemoryProfiler',
    'DetailedMemoryProfiler', 
    'PandasBenchmarks',
    'PolarsBenchmarks',
    'format_time',
    'format_memory',
    'calculate_speedup',
    'calculate_memory_efficiency',
    'get_system_info',
    'POLARS_AVAILABLE'
]
