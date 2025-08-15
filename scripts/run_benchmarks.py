#!/usr/bin/env python3
"""
Batch Benchmark Runner

This script runs comprehensive benchmarks across multiple dataset sizes
and operations, generating detailed reports and analysis.

Usage:
    python scripts/run_benchmarks.py [options]

Options:
    --datasets small,medium,large    Dataset sizes to test
    --operations all                 Operations to benchmark  
    --iterations 3                   Number of test iterations
    --output results/                Output directory
    --format csv,json                Output formats
    --no-lazy                        Disable lazy evaluation tests

Author: Polars vs Pandas Benchmarking Project
Date: August 2025
"""

import sys
import argparse
import time
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="Run comprehensive Polars vs Pandas benchmarks",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python scripts/run_benchmarks.py
  python scripts/run_benchmarks.py --datasets small,medium --iterations 5
  python scripts/run_benchmarks.py --operations filtering,sorting --no-lazy
        """
    )
    
    parser.add_argument(
        '--datasets',
        default='small,medium,large',
        help='Dataset sizes to test (default: small,medium,large)'
    )
    
    parser.add_argument(
        '--operations', 
        default='all',
        help='Operations to benchmark (default: all)'
    )
    
    parser.add_argument(
        '--iterations',
        type=int,
        default=3,
        help='Number of test iterations (default: 3)'
    )
    
    parser.add_argument(
        '--output',
        default='results',
        help='Output directory (default: results)'
    )
    
    parser.add_argument(
        '--format',
        default='csv,json',
        help='Output formats (default: csv,json)'
    )
    
    parser.add_argument(
        '--no-lazy',
        action='store_true',
        help='Disable lazy evaluation tests'
    )
    
    parser.add_argument(
        '--verbose',
        action='store_true', 
        help='Enable verbose output'
    )
    
    parser.add_argument(
        '--quick',
        action='store_true',
        help='Run quick test with smaller datasets'
    )
    
    return parser.parse_args()

def setup_datasets(dataset_names, quick=False):
    """Setup datasets for benchmarking"""
    from data_generator import generate_synthetic_dataset
    import pandas as pd
    
    # Dataset configurations
    if quick:
        dataset_configs = {
            'small': {'rows': 1000, 'categories': 5},
            'medium': {'rows': 5000, 'categories': 10},
            'large': {'rows': 10000, 'categories': 15}
        }
    else:
        dataset_configs = {
            'small': {'rows': 10000, 'categories': 10},
            'medium': {'rows': 50000, 'categories': 20}, 
            'large': {'rows': 100000, 'categories': 50},
            'xlarge': {'rows': 500000, 'categories': 100}
        }
    
    datasets = {}
    
    for name in dataset_names:
        if name not in dataset_configs:
            print(f"⚠️  Unknown dataset '{name}', skipping")
            continue
            
        config = dataset_configs[name]
        print(f"📊 Generating {name} dataset ({config['rows']:,} rows)...")
        
        data = generate_synthetic_dataset(
            num_rows=config['rows'],
            num_categories=config['categories'],
            with_nulls=True
        )
        
        datasets[name] = pd.DataFrame(data)
        
        # Save dataset for future use
        output_path = Path('data/generated') / f"{name}_dataset.csv"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        datasets[name].to_csv(output_path, index=False)
        
        print(f"   ✅ Saved to {output_path}")
    
    return datasets

def main():
    """Main benchmark execution function"""
    args = parse_arguments()
    
    print("🚀 COMPREHENSIVE POLARS vs PANDAS BENCHMARKS")
    print("=" * 60)
    print(f"⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"📊 Dataset sizes: {args.datasets}")
    print(f"⚙️  Operations: {args.operations}")
    print(f"🔄 Iterations: {args.iterations}")
    print(f"💤 Lazy evaluation: {'No' if args.no_lazy else 'Yes'}")
    print(f"📁 Output: {args.output}")
    print("=" * 60)
    
    # Import required modules
    try:
        from benchmark_runner import ComprehensiveBenchmarkRunner
        print("✅ Benchmark runner imported")
    except ImportError as e:
        print(f"❌ Failed to import benchmark runner: {e}")
        return 1
    
    # Parse dataset names
    dataset_names = [name.strip() for name in args.datasets.split(',')]
    
    # Setup datasets
    print(f"\\n📊 Setting up {len(dataset_names)} datasets...")
    try:
        datasets = setup_datasets(dataset_names, quick=args.quick)
        print(f"✅ {len(datasets)} datasets ready")
    except Exception as e:
        print(f"❌ Dataset setup failed: {e}")
        return 1
    
    if not datasets:
        print("❌ No datasets available for benchmarking")
        return 1
    
    # Parse operations
    if args.operations.lower() == 'all':
        operations = [
            'filtering', 'complex_filtering', 'aggregation', 
            'groupby_multiple', 'sorting', 'string_operations', 
            'null_handling', 'memory_efficiency'
        ]
    else:
        operations = [op.strip() for op in args.operations.split(',')]
    
    print(f"\\n⚙️  Testing {len(operations)} operations:")
    for op in operations:
        print(f"   • {op}")
    
    # Initialize benchmark runner
    print(f"\\n🔧 Initializing benchmark runner...")
    try:
        runner = ComprehensiveBenchmarkRunner(verbose=args.verbose)
        print("✅ Benchmark runner ready")
    except Exception as e:
        print(f"❌ Runner initialization failed: {e}")
        return 1
    
    # Run benchmarks
    print(f"\\n🏃 Starting benchmark execution...")
    benchmark_start = time.time()
    
    try:
        results = runner.run_comprehensive_benchmark(
            datasets=datasets,
            operations=operations,
            iterations=args.iterations,
            include_lazy=not args.no_lazy
        )
        
        benchmark_time = time.time() - benchmark_start
        print(f"✅ Benchmarks completed in {benchmark_time:.1f} seconds")
        print(f"📊 Total test results: {len(results)}")
        
    except Exception as e:
        print(f"❌ Benchmark execution failed: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    # Generate reports
    print(f"\\n📋 Generating performance reports...")
    try:
        output_dir = Path(args.output)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Parse output formats
        formats = [fmt.strip() for fmt in args.format.split(',')]
        
        # Save raw results
        if 'csv' in formats:
            csv_path = output_dir / f"benchmark_results_{timestamp}.csv"
            results.to_csv(csv_path, index=False)
            print(f"✅ CSV results: {csv_path}")
        
        if 'json' in formats:
            json_path = output_dir / f"benchmark_results_{timestamp}.json"
            results.to_json(json_path, orient='records', indent=2)
            print(f"✅ JSON results: {json_path}")
        
        # Generate performance report
        report_path = output_dir / f"performance_report_{timestamp}.json"
        report = runner.generate_performance_report(results, str(report_path))
        print(f"✅ Performance report: {report_path}")
        
    except Exception as e:
        print(f"❌ Report generation failed: {e}")
        return 1
    
    # Print summary
    print(f"\\n" + "=" * 60)
    print("🎉 BENCHMARK EXECUTION COMPLETED")
    print("=" * 60)
    
    # Quick performance summary
    if len(results) > 0:
        try:
            pandas_avg = results[results['library'] == 'pandas']['execution_time_seconds'].mean()
            polars_results = results[results['library'] == 'polars']
            
            if len(polars_results) > 0:
                polars_avg = polars_results['execution_time_seconds'].mean()
                overall_speedup = pandas_avg / polars_avg if polars_avg > 0 else 0
                
                print(f"📈 Overall Polars speedup: {overall_speedup:.1f}x")
                
                # Best performing operation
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
                    best_op, best_speedup = operation_speedups[0]
                    print(f"🏆 Best operation: {best_op} ({best_speedup:.1f}x speedup)")
            
        except Exception as e:
            print(f"⚠️  Could not calculate summary statistics: {e}")
    
    total_time = time.time() - benchmark_start
    print(f"⏰ Total execution time: {total_time:.1f} seconds")
    print(f"📁 Results saved to: {output_dir}")
    
    print(f"\\n📋 Next steps:")
    print(f"   1. Analyze results: jupyter notebook notebooks/benchmark_analysis.ipynb")
    print(f"   2. View report: {report_path}")
    print(f"   3. Share results with your team!")
    
    return 0

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\\n\\n⚠️ Benchmark interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\\n\\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
