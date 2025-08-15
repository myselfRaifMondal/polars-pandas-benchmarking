#!/usr/bin/env python3
"""
Quick Test Script for Polars vs Pandas Benchmarking Project

This script runs a fast validation test to ensure everything is working correctly.
Run this after installation to verify your setup.

Usage:
    python quick_test.py

Author: Polars vs Pandas Benchmarking Project
Date: August 2025
"""

import sys
import time
import traceback
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_imports():
    """Test that all required modules can be imported"""
    print("🔍 Testing imports...")
    
    try:
        import pandas as pd
        print(f"   ✅ Pandas {pd.__version__}")
    except ImportError as e:
        print(f"   ❌ Pandas import failed: {e}")
        return False
    
    try:
        import numpy as np
        print(f"   ✅ NumPy {np.__version__}")
    except ImportError as e:
        print(f"   ❌ NumPy import failed: {e}")
        return False
    
    try:
        import polars as pl
        print(f"   ✅ Polars {pl.__version__}")
        polars_available = True
    except ImportError as e:
        print(f"   ⚠️  Polars not available: {e}")
        polars_available = False
    
    try:
        import psutil
        print(f"   ✅ Psutil {psutil.__version__}")
    except ImportError as e:
        print(f"   ❌ Psutil import failed: {e}")
        return False
    
    return True, polars_available

def test_data_generation():
    """Test synthetic data generation"""
    print("\\n🎲 Testing data generation...")
    
    try:
        from data_generator import generate_synthetic_dataset
        
        # Generate small test dataset
        start_time = time.time()
        data = generate_synthetic_dataset(
            num_rows=1000, 
            num_categories=5, 
            with_nulls=True
        )
        generation_time = time.time() - start_time
        
        # Validate data structure
        expected_columns = [
            'id', 'random_int', 'small_int', 'random_float', 'price', 
            'percentage', 'category', 'status', 'region', 'date', 
            'is_active', 'description'
        ]
        
        actual_columns = set(data.keys())
        missing_columns = set(expected_columns) - actual_columns
        
        if missing_columns:
            print(f"   ❌ Missing columns: {missing_columns}")
            return False
        
        # Check data types and null values
        has_nulls = any(None in values for values in data.values() if isinstance(values, list))
        
        print(f"   ✅ Generated {len(data['id'])} rows with {len(data.keys())} columns")
        print(f"   ✅ Generation time: {generation_time:.3f} seconds")
        print(f"   ✅ Null values present: {has_nulls}")
        
        return True, data
        
    except Exception as e:
        print(f"   ❌ Data generation failed: {e}")
        traceback.print_exc()
        return False, None

def test_pandas_operations(data):
    """Test Pandas benchmarking operations"""
    print("\\n🐼 Testing Pandas operations...")
    
    try:
        import pandas as pd
        from pandas_examples import PandasBenchmarks
        
        # Create DataFrame
        df = pd.DataFrame(data)
        print(f"   ✅ DataFrame created: {df.shape}")
        
        # Initialize benchmarks
        benchmarks = PandasBenchmarks()
        
        # Test filtering
        filtered_df, filter_time = benchmarks.benchmark_filtering(df, 'status', 'active')
        print(f"   ✅ Filtering: {filter_time:.4f}s, {len(filtered_df)} rows")
        
        # Test aggregation
        agg_result, agg_time = benchmarks.benchmark_aggregation(df, 'category', 'price', 'mean')
        print(f"   ✅ Aggregation: {agg_time:.4f}s, {len(agg_result)} groups")
        
        # Test sorting
        sorted_df, sort_time = benchmarks.benchmark_sorting(df, ['price'], ascending=[False])
        print(f"   ✅ Sorting: {sort_time:.4f}s")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Pandas operations failed: {e}")
        traceback.print_exc()
        return False

def test_polars_operations(data, polars_available):
    """Test Polars benchmarking operations"""
    print("\\n⚡ Testing Polars operations...")
    
    if not polars_available:
        print("   ⏭️  Skipping Polars tests (not installed)")
        return True
    
    try:
        import polars as pl
        from polars_examples import PolarsBenchmarks
        
        # Create DataFrame
        df = pl.DataFrame(data)
        print(f"   ✅ DataFrame created: {df.shape}")
        
        # Initialize benchmarks  
        benchmarks = PolarsBenchmarks()
        
        # Test filtering
        filtered_df, filter_time = benchmarks.benchmark_filtering(df, 'status', 'active')
        print(f"   ✅ Filtering: {filter_time:.4f}s, {len(filtered_df)} rows")
        
        # Test aggregation
        agg_result, agg_time = benchmarks.benchmark_aggregation(df, 'category', 'price', 'mean')
        print(f"   ✅ Aggregation: {agg_time:.4f}s, {len(agg_result)} groups")
        
        # Test sorting
        sorted_df, sort_time = benchmarks.benchmark_sorting(df, ['price'], ascending=[False])
        print(f"   ✅ Sorting: {sort_time:.4f}s")
        
        # Test lazy evaluation
        df_lazy = df.lazy()
        lazy_result, lazy_time = benchmarks.benchmark_filtering(df_lazy, 'status', 'active', lazy=True)
        final_result = lazy_result.collect()
        print(f"   ✅ Lazy evaluation: {lazy_time:.4f}s, {len(final_result)} rows")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Polars operations failed: {e}")
        traceback.print_exc()
        return False

def test_memory_profiling():
    """Test memory profiling functionality"""
    print("\\n💾 Testing memory profiling...")
    
    try:
        from memory_profiler import MemoryProfiler
        
        profiler = MemoryProfiler()
        
        # Start profiling
        start_memory = profiler.start_profiling()
        print(f"   ✅ Started profiling at {start_memory / 1024 / 1024:.2f} MB")
        
        # Simulate some memory usage
        test_data = list(range(50000))  # Create some data
        
        # Stop profiling
        memory_stats = profiler.stop_profiling()
        print(f"   ✅ Memory used: {memory_stats['memory_used_mb']:.2f} MB")
        print(f"   ✅ Peak memory: {memory_stats['peak_memory_mb']:.2f} MB")
        
        # Cleanup
        del test_data
        
        return True
        
    except Exception as e:
        print(f"   ❌ Memory profiling failed: {e}")
        traceback.print_exc()
        return False

def test_benchmark_runner(polars_available):
    """Test the comprehensive benchmark runner"""
    print("\\n🏃 Testing benchmark runner...")
    
    try:
        import pandas as pd
        from benchmark_runner import ComprehensiveBenchmarkRunner
        from data_generator import generate_synthetic_dataset
        
        # Generate tiny test dataset
        test_data = generate_synthetic_dataset(num_rows=500, num_categories=3)
        datasets = {'quick_test': pd.DataFrame(test_data)}
        
        # Initialize runner
        runner = ComprehensiveBenchmarkRunner(
            polars_available=polars_available, 
            verbose=False
        )
        print(f"   ✅ Runner initialized (Polars: {polars_available})")
        
        # Run quick benchmark
        results = runner.run_comprehensive_benchmark(
            datasets=datasets,
            operations=['filtering', 'aggregation'],
            iterations=1,
            include_lazy=polars_available
        )
        
        print(f"   ✅ Benchmark completed: {len(results)} results")
        
        # Test report generation
        report = runner.generate_performance_report(results)
        print(f"   ✅ Report generated with {len(report.get('key_insights', []))} insights")
        
        return True, len(results)
        
    except Exception as e:
        print(f"   ❌ Benchmark runner failed: {e}")
        traceback.print_exc()
        return False, 0

def run_performance_comparison(polars_available):
    """Run a quick performance comparison if Polars is available"""
    if not polars_available:
        return
    
    print("\\n🏆 Quick performance comparison...")
    
    try:
        import pandas as pd
        import polars as pl
        import time
        from data_generator import generate_synthetic_dataset
        
        # Generate comparison data
        data = generate_synthetic_dataset(num_rows=10000, num_categories=10)
        df_pandas = pd.DataFrame(data)
        df_polars = pl.DataFrame(data)
        
        # Test filtering performance
        start_time = time.time()
        pandas_result = df_pandas[df_pandas['price'] > df_pandas['price'].mean()]
        pandas_time = time.time() - start_time
        
        start_time = time.time() 
        polars_result = df_polars.filter(pl.col('price') > pl.col('price').mean())
        polars_time = time.time() - start_time
        
        speedup = pandas_time / polars_time if polars_time > 0 else 0
        
        print(f"   📊 Filtering 10K rows:")
        print(f"      Pandas:  {pandas_time:.4f}s ({len(pandas_result)} rows)")
        print(f"      Polars:  {polars_time:.4f}s ({len(polars_result)} rows)")
        print(f"      Speedup: {speedup:.1f}x")
        
    except Exception as e:
        print(f"   ❌ Performance comparison failed: {e}")

def main():
    """Main test function"""
    print("🧪 QUICK TEST - Polars vs Pandas Benchmarking")
    print("=" * 60)
    
    total_start = time.time()
    
    # Test imports
    import_result = test_imports()
    if not isinstance(import_result, tuple):
        print("❌ Import test failed")
        return False
    
    imports_ok, polars_available = import_result
    if not imports_ok:
        print("❌ Critical imports failed - check installation")
        return False
    
    # Test data generation
    data_result = test_data_generation()
    if not isinstance(data_result, tuple) or not data_result[0]:
        print("❌ Data generation failed")
        return False
    
    _, test_data = data_result
    
    # Test Pandas operations
    if not test_pandas_operations(test_data):
        print("❌ Pandas operations failed")
        return False
    
    # Test Polars operations
    if not test_polars_operations(test_data, polars_available):
        print("❌ Polars operations failed")
        return False
    
    # Test memory profiling
    if not test_memory_profiling():
        print("❌ Memory profiling failed")
        return False
    
    # Test benchmark runner
    runner_result = test_benchmark_runner(polars_available)
    if not isinstance(runner_result, tuple) or not runner_result[0]:
        print("❌ Benchmark runner failed")
        return False
    
    _, num_results = runner_result
    
    # Run performance comparison
    run_performance_comparison(polars_available)
    
    # Final summary
    total_time = time.time() - total_start
    
    print("\\n" + "=" * 60)
    print("✅ ALL TESTS PASSED!")
    print("=" * 60)
    print(f"🕐 Total test time: {total_time:.2f} seconds")
    print(f"📊 Benchmark results: {num_results} tests completed")
    print(f"⚡ Polars available: {'Yes' if polars_available else 'No'}")
    print(f"🚀 Ready for full benchmarking!")
    print("=" * 60)
    
    print("\\n📋 Next steps:")
    if polars_available:
        print("   1. Run full benchmarks: python scripts/run_benchmarks.py")
        print("   2. Open Jupyter notebook: jupyter notebook notebooks/benchmark_analysis.ipynb")
        print("   3. Customize settings: edit config.py")
    else:
        print("   1. Install Polars: pip install polars")
        print("   2. Re-run this test: python quick_test.py")
        print("   3. Then run full benchmarks")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\\n\\n⚠️ Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\\n\\n❌ Unexpected error: {e}")
        traceback.print_exc()
        sys.exit(1)
