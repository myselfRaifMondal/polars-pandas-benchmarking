"""
Comprehensive Benchmark Runner for Polars vs Pandas Performance Comparison

This module provides a complete benchmarking framework for comparing Polars and 
Pandas performance across various data processing operations.

Author: Polars Benchmarking Project
Date: August 2025
"""

import time
import gc
import json
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional, Union, Any, Tuple
import tracemalloc
import psutil
import os
import warnings
warnings.filterwarnings('ignore')

# Try to import Polars
try:
    import polars as pl
    POLARS_AVAILABLE = True
except ImportError:
    POLARS_AVAILABLE = False
    pl = None

from memory_profiler import MemoryProfiler
from pandas_examples import PandasBenchmarks

if POLARS_AVAILABLE:
    from polars_examples import PolarsBenchmarks


class ComprehensiveBenchmarkRunner:
    """
    Comprehensive benchmarking framework for comparing Pandas and Polars performance
    """
    
    def __init__(self, polars_available: bool = POLARS_AVAILABLE, verbose: bool = True):
        """
        Initialize the benchmark runner
        
        Parameters:
        -----------
        polars_available : bool
            Whether Polars is available for benchmarking
        verbose : bool
            Whether to print detailed progress information
        """
        self.polars_available = polars_available
        self.verbose = verbose
        self.pandas_benchmarks = PandasBenchmarks()
        
        if self.polars_available:
            self.polars_benchmarks = PolarsBenchmarks()
            if self.verbose:
                print(f"✅ Polars {pl.__version__} is available")
        else:
            self.polars_benchmarks = None
            if self.verbose:
                print("⚠️  Polars is not available - install with: pip install polars")
        
        self.memory_profiler = MemoryProfiler()
        self.results = []
        self.system_info = self._get_system_info()
        
        if self.verbose:
            print(f"🔧 System: {self.system_info['cpu_count']} cores, "
                  f"{self.system_info['memory_gb']:.1f}GB RAM")
    
    def _get_system_info(self) -> Dict[str, Any]:
        """Get system information for benchmark context"""
        memory = psutil.virtual_memory()
        return {
            'cpu_count': psutil.cpu_count(),
            'memory_gb': memory.total / (1024**3),
            'python_version': f"{pd.__version__}",
            'pandas_version': pd.__version__,
            'polars_version': pl.__version__ if POLARS_AVAILABLE else None,
            'timestamp': datetime.now().isoformat()
        }
    
    def run_comprehensive_benchmark(
        self,
        datasets: Dict[str, pd.DataFrame],
        operations: Optional[List[str]] = None,
        iterations: int = 3,
        include_lazy: bool = True
    ) -> pd.DataFrame:
        """
        Run comprehensive benchmarks across all datasets and operations
        
        Parameters:
        -----------
        datasets : Dict[str, pd.DataFrame]
            Dictionary of dataset_name: pandas_dataframe pairs
        operations : List[str], optional
            List of operations to benchmark. If None, runs all operations
        iterations : int
            Number of iterations for each benchmark (for statistical reliability)
        include_lazy : bool
            Whether to include lazy evaluation benchmarks (Polars only)
        
        Returns:
        --------
        pd.DataFrame : Complete benchmark results
        """
        if operations is None:
            operations = [
                'filtering', 'complex_filtering', 'aggregation', 'groupby_multiple',
                'sorting', 'string_operations', 'null_handling', 'memory_efficiency'
            ]
        
        if self.verbose:
            print("=" * 80)
            print("🚀 COMPREHENSIVE POLARS vs PANDAS BENCHMARK")
            print("=" * 80)
            print(f"📊 Datasets: {len(datasets)}")
            print(f"⚙️  Operations: {len(operations)}")
            print(f"🔄 Iterations per test: {iterations}")
            print(f"💤 Lazy evaluation: {'Yes' if include_lazy else 'No'}")
            print("=" * 80)
        
        total_tests = len(datasets) * len(operations) * (2 if self.polars_available else 1)
        if self.polars_available and include_lazy:
            total_tests += len(datasets) * len(operations)
        
        test_count = 0
        
        for dataset_name, df_pandas in datasets.items():
            if self.verbose:
                print(f"\\n📁 Dataset: {dataset_name}")
                print(f"   Shape: {df_pandas.shape}")
                print(f"   Memory: {df_pandas.memory_usage(deep=True).sum() / 1024 / 1024:.2f} MB")
                print("-" * 60)
            
            # Convert to Polars if available
            df_polars = None
            df_polars_lazy = None
            
            if self.polars_available:
                try:
                    df_polars = pl.DataFrame(df_pandas)
                    if include_lazy:
                        df_polars_lazy = df_polars.lazy()
                except Exception as e:
                    if self.verbose:
                        print(f"⚠️  Failed to convert to Polars: {e}")
                    self.polars_available = False
            
            for operation in operations:
                if self.verbose:
                    print(f"\\n🔧 Testing: {operation}")
                
                # Run Pandas benchmarks
                test_count += 1
                if self.verbose:
                    print(f"   [{test_count}/{total_tests}] Pandas...")
                
                pandas_results = self._run_pandas_benchmark(
                    dataset_name, df_pandas, operation, iterations
                )
                self.results.extend(pandas_results)
                
                # Run Polars benchmarks (eager)
                if self.polars_available:
                    test_count += 1
                    if self.verbose:
                        print(f"   [{test_count}/{total_tests}] Polars (eager)...")
                    
                    polars_results = self._run_polars_benchmark(
                        dataset_name, df_polars, operation, iterations, lazy=False
                    )
                    self.results.extend(polars_results)
                    
                    # Run Polars benchmarks (lazy)
                    if include_lazy:
                        test_count += 1
                        if self.verbose:
                            print(f"   [{test_count}/{total_tests}] Polars (lazy)...")
                        
                        polars_lazy_results = self._run_polars_benchmark(
                            dataset_name, df_polars_lazy, operation, iterations, lazy=True
                        )
                        self.results.extend(polars_lazy_results)
                
                # Show preliminary results
                if self.verbose:
                    self._show_operation_summary(dataset_name, operation)
        
        # Convert results to DataFrame
        results_df = pd.DataFrame(self.results)
        
        if self.verbose:
            print("\\n" + "=" * 80)
            print("✅ BENCHMARK COMPLETED")
            print("=" * 80)
        
        return results_df
    
    def _run_pandas_benchmark(
        self,
        dataset_name: str,
        df: pd.DataFrame,
        operation: str,
        iterations: int
    ) -> List[Dict]:
        """Run Pandas benchmark for a specific operation"""
        results = []
        
        for i in range(iterations):
            # Start memory profiling
            self.memory_profiler.start_profiling()
            
            try:
                exec_time, result_size = self._execute_pandas_operation(df, operation)
                
                # Stop memory profiling
                memory_stats = self.memory_profiler.stop_profiling()
                
                result_dict = {
                    'dataset': dataset_name,
                    'operation': operation,
                    'library': 'pandas',
                    'evaluation': 'eager',
                    'iteration': i + 1,
                    'execution_time_seconds': exec_time,
                    'result_size': result_size,
                    'memory_used_mb': memory_stats['memory_used_mb'],
                    'peak_memory_mb': memory_stats['peak_memory_mb'],
                    'system_info': json.dumps(self.system_info)
                }
                
                results.append(result_dict)
                
            except Exception as e:
                if self.verbose:
                    print(f"      ❌ Error: {str(e)}")
                
                # Stop profiling even on error
                try:
                    self.memory_profiler.stop_profiling()
                except:
                    pass
        
        return results
    
    def _run_polars_benchmark(
        self,
        dataset_name: str,
        df: Union['pl.DataFrame', 'pl.LazyFrame'],
        operation: str,
        iterations: int,
        lazy: bool = False
    ) -> List[Dict]:
        """Run Polars benchmark for a specific operation"""
        results = []
        
        for i in range(iterations):
            # Start memory profiling
            self.memory_profiler.start_profiling()
            
            try:
                exec_time, result_size = self._execute_polars_operation(df, operation, lazy)
                
                # Stop memory profiling
                memory_stats = self.memory_profiler.stop_profiling()
                
                result_dict = {
                    'dataset': dataset_name,
                    'operation': operation,
                    'library': 'polars',
                    'evaluation': 'lazy' if lazy else 'eager',
                    'iteration': i + 1,
                    'execution_time_seconds': exec_time,
                    'result_size': result_size,
                    'memory_used_mb': memory_stats['memory_used_mb'],
                    'peak_memory_mb': memory_stats['peak_memory_mb'],
                    'system_info': json.dumps(self.system_info)
                }
                
                results.append(result_dict)
                
            except Exception as e:
                if self.verbose:
                    print(f"      ❌ Error: {str(e)}")
                
                # Stop profiling even on error
                try:
                    self.memory_profiler.stop_profiling()
                except:
                    pass
        
        return results
    
    def _execute_pandas_operation(self, df: pd.DataFrame, operation: str) -> Tuple[float, int]:
        """Execute a Pandas operation and return timing and result size"""
        
        if operation == 'filtering':
            result, exec_time = self.pandas_benchmarks.benchmark_filtering(
                df, 'status', 'active'
            )
            return exec_time, len(result)
        
        elif operation == 'complex_filtering':
            # Multi-condition filter
            start_time = time.time()
            result = df[
                (df['price'] > df['price'].quantile(0.5)) &
                (df['status'] == 'active') &
                (df['is_active'] == True)
            ]
            exec_time = time.time() - start_time
            return exec_time, len(result)
        
        elif operation == 'aggregation':
            result, exec_time = self.pandas_benchmarks.benchmark_aggregation(
                df, 'category', 'price', 'mean'
            )
            return exec_time, len(result)
        
        elif operation == 'groupby_multiple':
            agg_dict = {
                'price': ['mean', 'sum', 'count'],
                'random_int': ['min', 'max'],
                'percentage': 'std'
            }
            result, exec_time = self.pandas_benchmarks.benchmark_groupby_multiple(
                df, ['category', 'region'], agg_dict
            )
            return exec_time, len(result)
        
        elif operation == 'sorting':
            result, exec_time = self.pandas_benchmarks.benchmark_sorting(
                df, ['price', 'random_int'], ascending=[False, True]
            )
            return exec_time, len(result)
        
        elif operation == 'string_operations':
            start_time = time.time()
            result = df.assign(
                name_length=df['description'].str.len(),
                name_upper=df['description'].str.upper(),
                contains_data=df['description'].str.contains('data', na=False)
            )
            exec_time = time.time() - start_time
            return exec_time, len(result)
        
        elif operation == 'null_handling':
            start_time = time.time()
            result = df.dropna(subset=['price'])
            filled_df = df.fillna({'category': 'unknown'})
            exec_time = time.time() - start_time
            return exec_time, len(result)
        
        elif operation == 'memory_efficiency':
            start_time = time.time()
            # Simulate memory-intensive operations
            temp_df = df.copy()
            grouped = temp_df.groupby('category').agg({
                'price': ['sum', 'mean', 'std'],
                'random_int': ['min', 'max', 'median']
            })
            exec_time = time.time() - start_time
            return exec_time, len(grouped)
        
        else:
            return 0.0, 0
    
    def _execute_polars_operation(
        self, 
        df: Union['pl.DataFrame', 'pl.LazyFrame'], 
        operation: str, 
        lazy: bool = False
    ) -> Tuple[float, int]:
        """Execute a Polars operation and return timing and result size"""
        
        if operation == 'filtering':
            result, exec_time = self.polars_benchmarks.benchmark_filtering(
                df, 'status', 'active', lazy=lazy
            )
            return exec_time, len(result) if hasattr(result, '__len__') else len(result.collect()) if lazy else len(result)
        
        elif operation == 'complex_filtering':
            conditions = [
                {'column': 'price', 'op': '>', 'value': df.select(pl.col('price').median()).collect().item() if lazy else df['price'].median()},
                {'column': 'status', 'op': '==', 'value': 'active'},
                {'column': 'is_active', 'op': '==', 'value': True}
            ]
            result, exec_time = self.polars_benchmarks.benchmark_complex_filtering(
                df, conditions, lazy=lazy
            )
            return exec_time, len(result) if hasattr(result, '__len__') else len(result.collect()) if lazy else len(result)
        
        elif operation == 'aggregation':
            result, exec_time = self.polars_benchmarks.benchmark_aggregation(
                df, 'category', 'price', 'mean', lazy=lazy
            )
            return exec_time, len(result) if hasattr(result, '__len__') else len(result.collect()) if lazy else len(result)
        
        elif operation == 'groupby_multiple':
            agg_dict = {
                'price': ['mean', 'sum', 'count'],
                'random_int': ['min', 'max'],
                'percentage': ['std']
            }
            result, exec_time = self.polars_benchmarks.benchmark_groupby_multiple(
                df, ['category', 'region'], agg_dict, lazy=lazy
            )
            return exec_time, len(result) if hasattr(result, '__len__') else len(result.collect()) if lazy else len(result)
        
        elif operation == 'sorting':
            result, exec_time = self.polars_benchmarks.benchmark_sorting(
                df, ['price', 'random_int'], ascending=[False, True], lazy=lazy
            )
            return exec_time, len(result) if hasattr(result, '__len__') else len(result.collect()) if lazy else len(result)
        
        elif operation == 'string_operations':
            result, exec_time = self.polars_benchmarks.benchmark_string_operations(
                df, 'description', 'length', lazy=lazy
            )
            return exec_time, len(result) if hasattr(result, '__len__') else len(result.collect()) if lazy else len(result)
        
        elif operation == 'null_handling':
            result, exec_time = self.polars_benchmarks.benchmark_null_handling(
                df, 'price', 'drop', lazy=lazy
            )
            return exec_time, len(result) if hasattr(result, '__len__') else len(result.collect()) if lazy else len(result)
        
        elif operation == 'memory_efficiency':
            start_time = time.time()
            # Simulate memory-intensive operations
            result = df.group_by('category').agg([
                pl.col('price').sum().alias('price_sum'),
                pl.col('price').mean().alias('price_mean'),
                pl.col('price').std().alias('price_std'),
                pl.col('random_int').min().alias('random_int_min'),
                pl.col('random_int').max().alias('random_int_max'),
                pl.col('random_int').median().alias('random_int_median')
            ])
            
            if lazy and hasattr(result, 'collect'):
                result = result.collect()
            
            exec_time = time.time() - start_time
            return exec_time, len(result)
        
        else:
            return 0.0, 0
    
    def _show_operation_summary(self, dataset_name: str, operation: str):
        """Show a quick summary of the last operation results"""
        if not self.results:
            return
        
        # Get results for this dataset and operation
        relevant_results = [
            r for r in self.results 
            if r['dataset'] == dataset_name and r['operation'] == operation
        ]
        
        if not relevant_results:
            return
        
        # Group by library and evaluation type
        pandas_results = [r for r in relevant_results if r['library'] == 'pandas']
        polars_eager_results = [r for r in relevant_results if r['library'] == 'polars' and r['evaluation'] == 'eager']
        polars_lazy_results = [r for r in relevant_results if r['library'] == 'polars' and r['evaluation'] == 'lazy']
        
        def avg_time(results):
            return np.mean([r['execution_time_seconds'] for r in results]) if results else 0
        
        def avg_memory(results):
            return np.mean([r['peak_memory_mb'] for r in results]) if results else 0
        
        pandas_time = avg_time(pandas_results)
        polars_eager_time = avg_time(polars_eager_results)
        polars_lazy_time = avg_time(polars_lazy_results)
        
        print(f"      📊 Results:")
        print(f"         Pandas:        {pandas_time:.4f}s")
        
        if polars_eager_time > 0:
            speedup_eager = pandas_time / polars_eager_time if polars_eager_time > 0 else 0
            print(f"         Polars (eager): {polars_eager_time:.4f}s ({speedup_eager:.1f}x faster)")
        
        if polars_lazy_time > 0:
            speedup_lazy = pandas_time / polars_lazy_time if polars_lazy_time > 0 else 0
            print(f"         Polars (lazy):  {polars_lazy_time:.4f}s ({speedup_lazy:.1f}x faster)")
    
    def generate_performance_report(self, results_df: pd.DataFrame, save_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate a comprehensive performance analysis report
        
        Parameters:
        -----------
        results_df : pd.DataFrame
            Benchmark results DataFrame
        save_path : str, optional
            Path to save the report (JSON format)
        
        Returns:
        --------
        Dict[str, Any] : Complete performance report
        """
        if results_df.empty:
            return {}
        
        # Calculate average performance metrics
        summary_stats = results_df.groupby(['dataset', 'operation', 'library', 'evaluation']).agg({
            'execution_time_seconds': ['mean', 'std', 'min', 'max'],
            'peak_memory_mb': ['mean', 'std', 'min', 'max'],
            'result_size': 'mean'
        }).round(6)
        
        # Calculate speedup ratios
        speedup_analysis = {}
        
        for dataset in results_df['dataset'].unique():
            dataset_results = results_df[results_df['dataset'] == dataset]
            speedup_analysis[dataset] = {}
            
            for operation in dataset_results['operation'].unique():
                op_results = dataset_results[dataset_results['operation'] == operation]
                
                # Get average times
                pandas_time = op_results[op_results['library'] == 'pandas']['execution_time_seconds'].mean()
                
                polars_eager_time = op_results[
                    (op_results['library'] == 'polars') & (op_results['evaluation'] == 'eager')
                ]['execution_time_seconds'].mean()
                
                polars_lazy_time = op_results[
                    (op_results['library'] == 'polars') & (op_results['evaluation'] == 'lazy')
                ]['execution_time_seconds'].mean()
                
                speedups = {}
                if not pd.isna(pandas_time) and not pd.isna(polars_eager_time) and polars_eager_time > 0:
                    speedups['polars_eager_speedup'] = pandas_time / polars_eager_time
                
                if not pd.isna(pandas_time) and not pd.isna(polars_lazy_time) and polars_lazy_time > 0:
                    speedups['polars_lazy_speedup'] = pandas_time / polars_lazy_time
                
                speedup_analysis[dataset][operation] = speedups
        
        # Generate report
        report = {
            'benchmark_metadata': {
                'timestamp': datetime.now().isoformat(),
                'system_info': self.system_info,
                'polars_available': self.polars_available,
                'total_tests': len(results_df),
                'datasets_tested': len(results_df['dataset'].unique()),
                'operations_tested': len(results_df['operation'].unique())
            },
            'performance_summary': summary_stats.to_dict(),
            'speedup_analysis': speedup_analysis,
            'key_insights': self._generate_insights(results_df),
            'recommendations': self._generate_recommendations(results_df)
        }
        
        if save_path:
            with open(save_path, 'w') as f:
                # Use a custom JSON encoder for numpy types
                import json
                json.dump(report, f, indent=2, default=str)
            
            if self.verbose:
                print(f"📋 Performance report saved to: {save_path}")
        
        return report
    
    def _generate_insights(self, results_df: pd.DataFrame) -> List[str]:
        """Generate key insights from benchmark results"""
        insights = []
        
        if results_df.empty:
            return insights
        
        # Overall performance comparison
        pandas_avg = results_df[results_df['library'] == 'pandas']['execution_time_seconds'].mean()
        polars_avg = results_df[results_df['library'] == 'polars']['execution_time_seconds'].mean()
        
        if not pd.isna(pandas_avg) and not pd.isna(polars_avg) and polars_avg > 0:
            overall_speedup = pandas_avg / polars_avg
            insights.append(f"Polars is {overall_speedup:.1f}x faster than Pandas on average")
        
        # Memory efficiency
        pandas_memory = results_df[results_df['library'] == 'pandas']['peak_memory_mb'].mean()
        polars_memory = results_df[results_df['library'] == 'polars']['peak_memory_mb'].mean()
        
        if not pd.isna(pandas_memory) and not pd.isna(polars_memory) and polars_memory > 0:
            memory_efficiency = (pandas_memory - polars_memory) / pandas_memory * 100
            if memory_efficiency > 0:
                insights.append(f"Polars uses {memory_efficiency:.1f}% less memory than Pandas")
            else:
                insights.append(f"Polars uses {abs(memory_efficiency):.1f}% more memory than Pandas")
        
        # Best performing operations for Polars
        if 'library' in results_df.columns:
            operation_speedups = []
            for operation in results_df['operation'].unique():
                op_results = results_df[results_df['operation'] == operation]
                pandas_time = op_results[op_results['library'] == 'pandas']['execution_time_seconds'].mean()
                polars_time = op_results[op_results['library'] == 'polars']['execution_time_seconds'].mean()
                
                if not pd.isna(pandas_time) and not pd.isna(polars_time) and polars_time > 0:
                    speedup = pandas_time / polars_time
                    operation_speedups.append((operation, speedup))
            
            if operation_speedups:
                operation_speedups.sort(key=lambda x: x[1], reverse=True)
                best_operation = operation_speedups[0]
                insights.append(f"Polars shows best performance in {best_operation[0]} operations ({best_operation[1]:.1f}x speedup)")
        
        return insights
    
    def _generate_recommendations(self, results_df: pd.DataFrame) -> List[str]:
        """Generate recommendations based on benchmark results"""
        recommendations = []
        
        if results_df.empty:
            return recommendations
        
        # General recommendations
        if self.polars_available:
            recommendations.append("Consider migrating to Polars for performance-critical applications")
            recommendations.append("Use Polars lazy evaluation for complex data pipelines")
            recommendations.append("Polars streaming engine is recommended for large datasets")
        else:
            recommendations.append("Install Polars to take advantage of significant performance improvements")
        
        # Memory recommendations
        polars_memory = results_df[results_df['library'] == 'polars']['peak_memory_mb'].mean()
        if not pd.isna(polars_memory) and polars_memory > 0:
            recommendations.append("Use Polars for memory-constrained environments")
        
        # Operation-specific recommendations
        operations_tested = results_df['operation'].unique()
        if 'groupby_multiple' in operations_tested:
            recommendations.append("Use Polars for complex aggregation operations")
        if 'filtering' in operations_tested:
            recommendations.append("Leverage Polars' optimized filtering for data selection")
        
        return recommendations


if __name__ == "__main__":
    # Example usage
    from data_generator import generate_synthetic_dataset
    
    print("🚀 Running Comprehensive Benchmark Example...")
    
    # Generate test datasets
    small_data = generate_synthetic_dataset(num_rows=10000, num_categories=10)
    medium_data = generate_synthetic_dataset(num_rows=50000, num_categories=20)
    
    datasets = {
        'small_dataset': pd.DataFrame(small_data),
        'medium_dataset': pd.DataFrame(medium_data)
    }
    
    # Initialize benchmark runner
    runner = ComprehensiveBenchmarkRunner(verbose=True)
    
    # Run benchmarks
    results = runner.run_comprehensive_benchmark(
        datasets=datasets,
        operations=['filtering', 'aggregation', 'sorting'],
        iterations=2,
        include_lazy=True
    )
    
    # Generate report
    report = runner.generate_performance_report(results, 'benchmark_report.json')
    
    print("\\n✅ Benchmark completed successfully!")
    print(f"📊 Total tests run: {len(results)}")
    print(f"📋 Report generated: benchmark_report.json")
