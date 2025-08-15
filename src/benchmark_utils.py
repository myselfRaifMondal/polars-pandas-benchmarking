"""
Utility Functions for Polars vs Pandas Benchmarking

This module provides common utility functions used across the benchmarking framework.

Author: Polars vs Pandas Benchmarking Project
Date: August 2025
"""

import time
import json
import csv
import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
import psutil
import gc


def format_time(seconds: float) -> str:
    """
    Format time in a human-readable way
    
    Parameters:
    -----------
    seconds : float
        Time in seconds
    
    Returns:
    --------
    str : Formatted time string
    """
    if seconds < 0.001:
        return f"{seconds * 1000000:.1f}μs"
    elif seconds < 1:
        return f"{seconds * 1000:.1f}ms"
    elif seconds < 60:
        return f"{seconds:.2f}s"
    else:
        minutes = int(seconds // 60)
        remaining_seconds = seconds % 60
        return f"{minutes}m {remaining_seconds:.1f}s"


def format_memory(bytes_value: float) -> str:
    """
    Format memory in human-readable units
    
    Parameters:
    -----------
    bytes_value : float
        Memory in bytes
    
    Returns:
    --------
    str : Formatted memory string
    """
    if bytes_value < 1024:
        return f"{bytes_value:.1f}B"
    elif bytes_value < 1024**2:
        return f"{bytes_value/1024:.1f}KB"
    elif bytes_value < 1024**3:
        return f"{bytes_value/(1024**2):.1f}MB"
    else:
        return f"{bytes_value/(1024**3):.2f}GB"


def calculate_speedup(time1: float, time2: float) -> float:
    """
    Calculate speedup ratio between two execution times
    
    Parameters:
    -----------
    time1 : float
        Baseline time (usually slower)
    time2 : float
        Comparison time (usually faster)
    
    Returns:
    --------
    float : Speedup ratio (time1/time2)
    """
    if time2 <= 0:
        return 0.0
    return time1 / time2


def calculate_memory_efficiency(mem1: float, mem2: float) -> float:
    """
    Calculate memory efficiency improvement percentage
    
    Parameters:
    -----------
    mem1 : float
        Baseline memory usage
    mem2 : float
        Comparison memory usage
    
    Returns:
    --------
    float : Percentage improvement (negative if worse)
    """
    if mem1 <= 0:
        return 0.0
    return ((mem1 - mem2) / mem1) * 100


def validate_dataframes_equal(df1: Union[pd.DataFrame, Any], df2: Union[pd.DataFrame, Any], 
                            tolerance: float = 1e-10) -> bool:
    """
    Validate that two dataframes contain equivalent data
    
    Parameters:
    -----------
    df1, df2 : DataFrame
        DataFrames to compare
    tolerance : float
        Numerical tolerance for floating point comparisons
    
    Returns:
    --------
    bool : True if dataframes are equivalent
    """
    try:
        # Convert both to pandas for comparison
        if hasattr(df1, 'to_pandas'):
            df1_pd = df1.to_pandas()
        elif hasattr(df1, 'collect'):
            df1_pd = df1.collect().to_pandas()
        else:
            df1_pd = pd.DataFrame(df1)
        
        if hasattr(df2, 'to_pandas'):
            df2_pd = df2.to_pandas()
        elif hasattr(df2, 'collect'):
            df2_pd = df2.collect().to_pandas()
        else:
            df2_pd = pd.DataFrame(df2)
        
        # Check shapes
        if df1_pd.shape != df2_pd.shape:
            return False
        
        # Check columns
        if not df1_pd.columns.equals(df2_pd.columns):
            return False
        
        # Check values with tolerance for numerical columns
        for col in df1_pd.columns:
            if df1_pd[col].dtype in ['int64', 'float64']:
                if not np.allclose(df1_pd[col].fillna(0), df2_pd[col].fillna(0), 
                                 atol=tolerance, equal_nan=True):
                    return False
            else:
                if not df1_pd[col].equals(df2_pd[col]):
                    return False
        
        return True
        
    except Exception:
        return False


def get_system_info() -> Dict[str, Any]:
    """
    Get comprehensive system information
    
    Returns:
    --------
    Dict[str, Any] : System information
    """
    memory = psutil.virtual_memory()
    
    return {
        'timestamp': datetime.now().isoformat(),
        'cpu_count_physical': psutil.cpu_count(logical=False),
        'cpu_count_logical': psutil.cpu_count(logical=True),
        'memory_total_gb': memory.total / (1024**3),
        'memory_available_gb': memory.available / (1024**3),
        'memory_percent': memory.percent,
        'python_version': f"{pd.__version__}",
        'pandas_version': pd.__version__,
        'numpy_version': np.__version__
    }


def ensure_directory(path: Union[str, Path]) -> Path:
    """
    Ensure directory exists, create if necessary
    
    Parameters:
    -----------
    path : Union[str, Path]
        Directory path
    
    Returns:
    --------
    Path : Path object
    """
    path_obj = Path(path)
    path_obj.mkdir(parents=True, exist_ok=True)
    return path_obj


def save_results(results: Union[pd.DataFrame, Dict, List], 
               filepath: Union[str, Path], 
               format: str = 'csv') -> None:
    """
    Save benchmark results in various formats
    
    Parameters:
    -----------
    results : Union[pd.DataFrame, Dict, List]
        Results to save
    filepath : Union[str, Path]
        Output file path
    format : str
        Output format ('csv', 'json', 'parquet')
    """
    filepath = Path(filepath)
    ensure_directory(filepath.parent)
    
    if isinstance(results, pd.DataFrame):
        if format.lower() == 'csv':
            results.to_csv(filepath, index=False)
        elif format.lower() == 'json':
            results.to_json(filepath, orient='records', indent=2)
        elif format.lower() == 'parquet':
            results.to_parquet(filepath, index=False)
    else:
        if format.lower() == 'json':
            with open(filepath, 'w') as f:
                json.dump(results, f, indent=2, default=str)
        elif format.lower() == 'csv':
            if isinstance(results, list) and len(results) > 0 and isinstance(results[0], dict):
                df = pd.DataFrame(results)
                df.to_csv(filepath, index=False)


def load_results(filepath: Union[str, Path], format: str = 'auto') -> Union[pd.DataFrame, Dict, List]:
    """
    Load benchmark results from file
    
    Parameters:
    -----------
    filepath : Union[str, Path]
        Input file path
    format : str
        Input format ('auto', 'csv', 'json', 'parquet')
    
    Returns:
    --------
    Union[pd.DataFrame, Dict, List] : Loaded results
    """
    filepath = Path(filepath)
    
    if format == 'auto':
        format = filepath.suffix.lower().lstrip('.')
    
    if format == 'csv':
        return pd.read_csv(filepath)
    elif format == 'json':
        with open(filepath, 'r') as f:
            return json.load(f)
    elif format == 'parquet':
        return pd.read_parquet(filepath)
    else:
        raise ValueError(f"Unsupported format: {format}")


def create_summary_table(results: pd.DataFrame) -> pd.DataFrame:
    """
    Create a summary table from benchmark results
    
    Parameters:
    -----------
    results : pd.DataFrame
        Benchmark results
    
    Returns:
    --------
    pd.DataFrame : Summary table
    """
    if results.empty:
        return pd.DataFrame()
    
    summary = results.groupby(['dataset', 'operation', 'library']).agg({
        'execution_time_seconds': ['mean', 'std', 'min', 'max'],
        'peak_memory_mb': ['mean', 'std', 'min', 'max'],
        'result_size': 'mean'
    }).round(6)
    
    # Flatten column names
    summary.columns = ['_'.join(col).strip() for col in summary.columns.values]
    
    return summary.reset_index()


def generate_performance_insights(results: pd.DataFrame) -> List[str]:
    """
    Generate performance insights from benchmark results
    
    Parameters:
    -----------
    results : pd.DataFrame
        Benchmark results
    
    Returns:
    --------
    List[str] : List of insights
    """
    insights = []
    
    if results.empty:
        return insights
    
    try:
        # Overall performance comparison
        pandas_results = results[results['library'] == 'pandas']
        polars_results = results[results['library'] == 'polars']
        
        if len(pandas_results) > 0 and len(polars_results) > 0:
            pandas_avg = pandas_results['execution_time_seconds'].mean()
            polars_avg = polars_results['execution_time_seconds'].mean()
            
            if polars_avg > 0:
                overall_speedup = pandas_avg / polars_avg
                insights.append(f"Polars is {overall_speedup:.1f}x faster than Pandas on average")
        
        # Memory efficiency
        if len(pandas_results) > 0 and len(polars_results) > 0:
            pandas_memory = pandas_results['peak_memory_mb'].mean()
            polars_memory = polars_results['peak_memory_mb'].mean()
            
            if pandas_memory > 0:
                memory_efficiency = calculate_memory_efficiency(pandas_memory, polars_memory)
                if memory_efficiency > 0:
                    insights.append(f"Polars uses {memory_efficiency:.1f}% less memory than Pandas")
                else:
                    insights.append(f"Polars uses {abs(memory_efficiency):.1f}% more memory than Pandas")
        
        # Best performing operations
        operation_speedups = []
        for operation in results['operation'].unique():
            op_results = results[results['operation'] == operation]
            pandas_time = op_results[op_results['library'] == 'pandas']['execution_time_seconds'].mean()
            polars_time = op_results[op_results['library'] == 'polars']['execution_time_seconds'].mean()
            
            if not pd.isna(pandas_time) and not pd.isna(polars_time) and polars_time > 0:
                speedup = pandas_time / polars_time
                operation_speedups.append((operation, speedup))
        
        if operation_speedups:
            operation_speedups.sort(key=lambda x: x[1], reverse=True)
            best_operation, best_speedup = operation_speedups[0]
            insights.append(f"Best performance improvement in {best_operation}: {best_speedup:.1f}x speedup")
            
            worst_operation, worst_speedup = operation_speedups[-1]
            if worst_speedup < 1:
                insights.append(f"Polars shows slower performance in {worst_operation}: {1/worst_speedup:.1f}x slower")
    
    except Exception as e:
        insights.append(f"Error generating insights: {str(e)}")
    
    return insights


def cleanup_memory():
    """Force garbage collection and memory cleanup"""
    gc.collect()
    

def monitor_system_resources(duration: float = 10.0, interval: float = 1.0) -> List[Dict[str, Any]]:
    """
    Monitor system resources over time
    
    Parameters:
    -----------
    duration : float
        Monitoring duration in seconds
    interval : float
        Sampling interval in seconds
    
    Returns:
    --------
    List[Dict[str, Any]] : Resource usage samples
    """
    samples = []
    start_time = time.time()
    process = psutil.Process()
    
    while time.time() - start_time < duration:
        memory_info = process.memory_info()
        cpu_percent = process.cpu_percent()
        system_memory = psutil.virtual_memory()
        
        sample = {
            'timestamp': time.time() - start_time,
            'process_memory_mb': memory_info.rss / (1024**2),
            'process_cpu_percent': cpu_percent,
            'system_memory_percent': system_memory.percent,
            'system_cpu_percent': psutil.cpu_percent()
        }
        
        samples.append(sample)
        time.sleep(interval)
    
    return samples


if __name__ == "__main__":
    # Test utility functions
    print("🧪 Testing utility functions...")
    
    # Test time formatting
    print(f"Time formatting: {format_time(0.001234)} | {format_time(1.5)} | {format_time(65.5)}")
    
    # Test memory formatting  
    print(f"Memory formatting: {format_memory(1024)} | {format_memory(1024**2 * 5.5)} | {format_memory(1024**3 * 2.1)}")
    
    # Test speedup calculation
    speedup = calculate_speedup(10.0, 2.5)
    print(f"Speedup calculation: {speedup:.1f}x")
    
    # Test system info
    sys_info = get_system_info()
    print(f"System info: {sys_info['cpu_count_logical']} CPUs, {sys_info['memory_total_gb']:.1f}GB RAM")
    
    print("✅ Utility functions working correctly!")
