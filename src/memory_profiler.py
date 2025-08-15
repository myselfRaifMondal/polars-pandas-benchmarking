"""
Memory Profiler for Polars vs Pandas Benchmarking

This module provides memory usage tracking and profiling capabilities
for the benchmarking framework.

Author: Polars vs Pandas Benchmarking Project
Date: August 2025
"""

import gc
import tracemalloc
import psutil
import time
from typing import Dict, Optional, Any


class MemoryProfiler:
    """Memory usage profiler for benchmarking operations"""
    
    def __init__(self, trace_malloc: bool = True):
        """
        Initialize memory profiler
        
        Parameters:
        -----------
        trace_malloc : bool
            Whether to use Python's tracemalloc for detailed memory tracking
        """
        self.trace_malloc = trace_malloc
        self.start_memory = None
        self.process = psutil.Process()
        self._profiling_active = False
    
    def start_profiling(self) -> float:
        """
        Start memory profiling
        
        Returns:
        --------
        float : Starting memory usage in bytes
        """
        if self._profiling_active:
            self.stop_profiling()
        
        # Force garbage collection to get accurate baseline
        gc.collect()
        
        # Start tracemalloc if enabled
        if self.trace_malloc:
            tracemalloc.start()
        
        # Get starting memory
        memory_info = self.process.memory_info()
        self.start_memory = memory_info.rss
        self._profiling_active = True
        
        return self.start_memory
    
    def get_current_memory(self) -> Dict[str, float]:
        """
        Get current memory usage statistics
        
        Returns:
        --------
        Dict[str, float] : Memory statistics in MB
        """
        if not self._profiling_active:
            raise RuntimeError("Profiling not active. Call start_profiling() first.")
        
        memory_info = self.process.memory_info()
        current_memory = memory_info.rss
        
        stats = {
            'current_memory_mb': current_memory / 1024 / 1024,
            'memory_used_mb': (current_memory - self.start_memory) / 1024 / 1024 if self.start_memory else 0
        }
        
        if self.trace_malloc and tracemalloc.is_tracing():
            traced_current, traced_peak = tracemalloc.get_traced_memory()
            stats.update({
                'traced_current_mb': traced_current / 1024 / 1024,
                'traced_peak_mb': traced_peak / 1024 / 1024
            })
        
        return stats
    
    def stop_profiling(self) -> Dict[str, float]:
        """
        Stop profiling and return comprehensive memory statistics
        
        Returns:
        --------
        Dict[str, float] : Complete memory statistics
        """
        if not self._profiling_active:
            return {}
        
        # Get final memory readings
        memory_info = self.process.memory_info()
        end_memory = memory_info.rss
        
        stats = {
            'start_memory_mb': self.start_memory / 1024 / 1024 if self.start_memory else 0,
            'end_memory_mb': end_memory / 1024 / 1024,
            'memory_used_mb': (end_memory - self.start_memory) / 1024 / 1024 if self.start_memory else 0
        }
        
        # Get tracemalloc statistics if available
        if self.trace_malloc and tracemalloc.is_tracing():
            traced_current, traced_peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            
            stats.update({
                'traced_current_mb': traced_current / 1024 / 1024,
                'traced_peak_mb': traced_peak / 1024 / 1024,
                'peak_memory_mb': traced_peak / 1024 / 1024
            })
        else:
            # Use RSS as peak estimate
            stats['peak_memory_mb'] = max(stats['start_memory_mb'], stats['end_memory_mb'])
        
        # Add system memory info
        system_memory = psutil.virtual_memory()
        stats.update({
            'system_memory_total_gb': system_memory.total / 1024 / 1024 / 1024,
            'system_memory_used_percent': system_memory.percent
        })
        
        self._profiling_active = False
        return stats
    
    def profile_function(self, func, *args, **kwargs) -> tuple:
        """
        Profile a function call and return result with memory statistics
        
        Parameters:
        -----------
        func : callable
            Function to profile
        *args, **kwargs : arguments to pass to function
        
        Returns:
        --------
        tuple : (function_result, memory_stats, execution_time)
        """
        self.start_profiling()
        start_time = time.time()
        
        try:
            result = func(*args, **kwargs)
            execution_time = time.time() - start_time
            memory_stats = self.stop_profiling()
            
            return result, memory_stats, execution_time
            
        except Exception as e:
            execution_time = time.time() - start_time
            memory_stats = self.stop_profiling()
            memory_stats['error'] = str(e)
            
            raise e
    
    def __enter__(self):
        """Context manager entry"""
        self.start_profiling()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.stop_profiling()


class DetailedMemoryProfiler(MemoryProfiler):
    """Enhanced memory profiler with detailed tracking"""
    
    def __init__(self):
        super().__init__(trace_malloc=True)
        self.snapshots = []
        self.checkpoint_names = []
    
    def take_snapshot(self, name: str = None) -> None:
        """
        Take a memory snapshot at current point
        
        Parameters:
        -----------
        name : str
            Optional name for the snapshot
        """
        if not tracemalloc.is_tracing():
            return
        
        snapshot = tracemalloc.take_snapshot()
        self.snapshots.append(snapshot)
        self.checkpoint_names.append(name or f"snapshot_{len(self.snapshots)}")
    
    def get_top_memory_consumers(self, snapshot_index: int = -1, limit: int = 10) -> list:
        """
        Get top memory consuming code locations
        
        Parameters:
        -----------
        snapshot_index : int
            Index of snapshot to analyze (-1 for latest)
        limit : int
            Number of top consumers to return
        
        Returns:
        --------
        list : Top memory consuming locations
        """
        if not self.snapshots:
            return []
        
        snapshot = self.snapshots[snapshot_index]
        top_stats = snapshot.statistics('lineno')
        
        return [
            {
                'filename': stat.traceback.format()[0].split(',')[0].strip(),
                'line_number': stat.traceback.format()[0].split(',')[1].strip(),
                'memory_mb': stat.size / 1024 / 1024,
                'count': stat.count
            }
            for stat in top_stats[:limit]
        ]
    
    def compare_snapshots(self, snapshot1_index: int = 0, snapshot2_index: int = -1) -> Dict[str, Any]:
        """
        Compare two memory snapshots
        
        Parameters:
        -----------
        snapshot1_index : int
            Index of first snapshot
        snapshot2_index : int  
            Index of second snapshot
        
        Returns:
        --------
        Dict[str, Any] : Comparison results
        """
        if len(self.snapshots) < 2:
            return {}
        
        snapshot1 = self.snapshots[snapshot1_index]
        snapshot2 = self.snapshots[snapshot2_index]
        
        # Compare snapshots
        top_stats = snapshot2.compare_to(snapshot1, 'lineno')
        
        total_diff = sum(stat.size_diff for stat in top_stats) / 1024 / 1024
        
        return {
            'name1': self.checkpoint_names[snapshot1_index],
            'name2': self.checkpoint_names[snapshot2_index], 
            'total_diff_mb': total_diff,
            'top_differences': [
                {
                    'filename': stat.traceback.format()[0].split(',')[0].strip(),
                    'line_number': stat.traceback.format()[0].split(',')[1].strip(),
                    'size_diff_mb': stat.size_diff / 1024 / 1024,
                    'count_diff': stat.count_diff
                }
                for stat in top_stats[:10] if abs(stat.size_diff) > 1024  # Only significant differences
            ]
        }


def get_system_memory_info() -> Dict[str, Any]:
    """
    Get comprehensive system memory information
    
    Returns:
    --------
    Dict[str, Any] : System memory statistics
    """
    memory = psutil.virtual_memory()
    swap = psutil.swap_memory()
    
    return {
        'total_memory_gb': memory.total / 1024 / 1024 / 1024,
        'available_memory_gb': memory.available / 1024 / 1024 / 1024,
        'used_memory_gb': memory.used / 1024 / 1024 / 1024,
        'memory_percent': memory.percent,
        'total_swap_gb': swap.total / 1024 / 1024 / 1024,
        'used_swap_gb': swap.used / 1024 / 1024 / 1024,
        'swap_percent': swap.percent,
        'cpu_count': psutil.cpu_count(),
        'cpu_count_logical': psutil.cpu_count(logical=True)
    }


def monitor_memory_usage(duration: float = 60.0, interval: float = 1.0) -> list:
    """
    Monitor system memory usage over time
    
    Parameters:
    -----------
    duration : float
        Duration to monitor in seconds
    interval : float
        Sampling interval in seconds
    
    Returns:
    --------
    list : Memory usage samples over time
    """
    samples = []
    start_time = time.time()
    process = psutil.Process()
    
    while time.time() - start_time < duration:
        memory_info = process.memory_info()
        system_memory = psutil.virtual_memory()
        
        sample = {
            'timestamp': time.time() - start_time,
            'process_memory_mb': memory_info.rss / 1024 / 1024,
            'system_memory_percent': system_memory.percent,
            'system_available_gb': system_memory.available / 1024 / 1024 / 1024
        }
        
        samples.append(sample)
        time.sleep(interval)
    
    return samples


if __name__ == "__main__":
    # Example usage and testing
    print("🧪 Testing Memory Profiler...")
    
    # Basic profiler test
    profiler = MemoryProfiler()
    profiler.start_profiling()
    
    # Create some test data
    test_data = [i for i in range(100000)]
    
    # Get memory stats
    memory_stats = profiler.stop_profiling()
    
    print("Basic profiler results:")
    for key, value in memory_stats.items():
        print(f"  {key}: {value:.2f}" if isinstance(value, float) else f"  {key}: {value}")
    
    # Test detailed profiler
    print("\\nTesting detailed profiler...")
    detailed_profiler = DetailedMemoryProfiler()
    
    with detailed_profiler:
        detailed_profiler.take_snapshot("start")
        
        # Create more test data
        more_data = [[i] * 1000 for i in range(1000)]
        
        detailed_profiler.take_snapshot("after_creation")
        
        # Cleanup
        del more_data
        
        detailed_profiler.take_snapshot("after_cleanup")
    
    # Compare snapshots
    if len(detailed_profiler.snapshots) >= 2:
        comparison = detailed_profiler.compare_snapshots(0, 1)
        print(f"Memory difference: {comparison.get('total_diff_mb', 0):.2f} MB")
    
    # System info
    system_info = get_system_memory_info()
    print(f"\\nSystem memory: {system_info['total_memory_gb']:.1f}GB total, {system_info['available_memory_gb']:.1f}GB available")
    
    print("✅ Memory profiler test completed!")
