# Polars vs Pandas Benchmarking Project

A comprehensive benchmarking framework for comparing **Polars** and **Pandas** performance across filtering, aggregation, group-by operations, and memory usage.

## 🎯 Project Overview

This project provides a complete benchmarking suite to evaluate:
- **Execution Times**: Filtering, aggregation, complex group-by, sorting operations
- **Memory Usage**: Peak memory consumption and memory efficiency
- **Scalability**: Performance across different dataset sizes
- **Real-world Scenarios**: Representative data processing workflows

## 📦 Installation

### Prerequisites
- Python 3.8+
- pip package manager

### Step 1: Install Core Dependencies
```bash
pip install pandas numpy psutil datetime
```

### Step 2: Install Polars
```bash
# Standard installation
pip install polars

# For legacy CPUs without AVX2 support
pip install polars-lts-cpu

# With all optional features
pip install "polars[all]"

# With specific features (numpy, pandas compatibility)
pip install "polars[numpy,pandas]"
```

### Step 3: Install Additional Benchmarking Tools
```bash
# For advanced memory profiling
pip install memory-profiler

# For data visualization (optional)
pip install matplotlib seaborn plotly

# For Jupyter notebooks
pip install jupyter notebook
```

### Step 4: Verify Installation
```python
import polars as pl
import pandas as pd
import numpy as np

print(f"Polars version: {pl.__version__}")
print(f"Pandas version: {pd.__version__}")
print("✅ All dependencies installed successfully!")
```

## 🚀 Quick Start

### Basic Benchmarking
```python
from src.benchmark_runner import ComprehensiveBenchmarkRunner
from src.data_generator import generate_synthetic_dataset
import pandas as pd

# Generate test data
data = generate_synthetic_dataset(num_rows=100000, num_categories=50)
df_pandas = pd.DataFrame(data)

# Run benchmarks
runner = ComprehensiveBenchmarkRunner(polars_available=True)
datasets = {'test_dataset': df_pandas}

results = runner.run_benchmark_suite(
    datasets, 
    operations_to_test=['filtering', 'aggregation', 'groupby_multiple', 'sorting']
)

# Generate report
report = runner.generate_report()
```

### Advanced Benchmarking with Custom Datasets
```python
# Load your own data
df = pd.read_csv('your_data.csv')

# Run specific operations
from src.pandas_examples import PandasBenchmarks
from src.polars_examples import PolarsBenchmarks

pandas_bench = PandasBenchmarks()
polars_bench = PolarsBenchmarks()

# Compare filtering performance
df_polars = pl.DataFrame(df)

_, pandas_time = pandas_bench.benchmark_filtering(df, 'column', 'value')
_, polars_time = polars_bench.benchmark_filtering(df_polars, 'column', 'value')

print(f"Pandas: {pandas_time:.4f}s")
print(f"Polars: {polars_time:.4f}s")
print(f"Speedup: {pandas_time/polars_time:.1f}x")
```

## 📁 Project Structure

```
polars_benchmarking_project/
├── README.md                    # This file
├── requirements.txt             # Python dependencies
├── src/
│   ├── benchmark_runner.py      # Main benchmarking framework
│   ├── data_generator.py        # Synthetic data generation
│   ├── memory_profiler.py       # Memory usage tracking
│   ├── pandas_examples.py       # Pandas-specific operations
│   ├── polars_examples.py       # Polars-specific operations
│   └── benchmark_utils.py       # Utility functions
├── data/
│   └── generated/               # Generated test datasets
├── results/
│   └── benchmarks/              # Benchmark results and reports
├── notebooks/
│   └── benchmark_analysis.ipynb # Analysis notebook
└── scripts/
    ├── setup.py                 # Environment setup
    └── run_benchmarks.py        # Batch benchmark runner
```

## 🔧 Key Features

### Synthetic Data Generation
- **Representative datasets** with various data types
- **Configurable size** and complexity
- **Null value handling** for realistic scenarios
- **Multiple data distributions** (normal, uniform, categorical)

### Comprehensive Benchmarking
- **Filtering operations**: Single and multi-condition filters
- **Aggregation functions**: Sum, mean, count, min, max, std
- **Complex group-by**: Multi-column grouping with multiple aggregations
- **Sorting**: Multi-column sorting with mixed order
- **Memory profiling**: Peak memory usage and efficiency tracking

### Performance Analysis
- **Execution time comparison** between libraries
- **Memory usage analysis** with peak consumption tracking
- **Scalability testing** across different dataset sizes
- **Statistical validation** with multiple test runs

## 📊 Expected Results

Based on industry benchmarks, you can expect:

### Performance Improvements with Polars
- **Filtering**: 5-30x faster than Pandas
- **Aggregation**: 3-15x faster than Pandas
- **Group-by operations**: 2-10x faster than Pandas
- **CSV Reading**: 5-50x faster than Pandas

### Memory Efficiency
- **Lower memory footprint**: 2-5x less RAM usage
- **Better memory management**: Reduced memory fragmentation
- **Streaming capabilities**: Handle larger-than-memory datasets

## 🏃‍♂️ Running Benchmarks

### Command Line Interface
```bash
# Run full benchmark suite
python scripts/run_benchmarks.py --datasets small,medium,large

# Run specific operations
python scripts/run_benchmarks.py --operations filtering,aggregation

# Custom dataset size
python scripts/run_benchmarks.py --rows 1000000 --categories 100
```

### Programmatic Interface
```python
# Initialize benchmark runner
from src.benchmark_runner import ComprehensiveBenchmarkRunner

runner = ComprehensiveBenchmarkRunner(polars_available=True)

# Create custom datasets
datasets = {
    'small': generate_synthetic_dataset(10000),
    'medium': generate_synthetic_dataset(100000),
    'large': generate_synthetic_dataset(1000000)
}

# Run benchmarks
results = runner.run_benchmark_suite(datasets)

# Export results
results_df = runner.generate_report()
results_df.to_csv('benchmark_results.csv', index=False)
```

## 📈 Analyzing Results

### Jupyter Notebook Analysis
Open `notebooks/benchmark_analysis.ipynb` for:
- **Interactive visualizations** of performance comparisons
- **Statistical analysis** of benchmark results
- **Scaling behavior** analysis across dataset sizes
- **Memory usage patterns** visualization

### Metrics Included
- **Execution time** (seconds)
- **Memory usage** (MB)
- **Peak memory** (MB)
- **Speedup ratios** (Polars vs Pandas)
- **Memory efficiency** ratios

## 🔍 Troubleshooting

### Common Issues

1. **Polars Installation Error**:
   ```bash
   # Try legacy CPU version
   pip install polars-lts-cpu
   ```

2. **Out of Memory**:
   ```python
   # Reduce dataset size
   data = generate_synthetic_dataset(num_rows=10000)  # Start smaller
   ```

3. **Slow Performance**:
   ```python
   # Enable Polars streaming engine
   import polars as pl
   pl.Config.set_engine_affinity(engine="streaming")
   ```

### Performance Tips

1. **Use appropriate data types**: Polars performs better with proper type inference
2. **Leverage lazy evaluation**: Use `pl.LazyFrame` for better optimization
3. **Batch operations**: Group multiple operations for better performance
4. **Memory management**: Use `gc.collect()` between benchmarks

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add new benchmark scenarios or optimizations
4. Submit a pull request

## 📚 References

- [Polars Documentation](https://docs.pola.rs/)
- [Polars vs Pandas Comparison](https://www.pola.rs/posts/benchmarks/)
- [Memory Profiling in Python](https://docs.python.org/3/library/tracemalloc.html)
- [Performance Testing Best Practices](https://realpython.com/python-profiling/)

## 🏆 Expected Benchmark Results

### Typical Performance Gains (Polars vs Pandas)
| Operation | Dataset Size | Speedup | Memory Savings |
|-----------|-------------|---------|----------------|
| CSV Reading | 1GB | 10-30x | 60-80% |
| Filtering | 10M rows | 5-20x | 40-70% |
| Group-by | 1M rows | 3-15x | 50-75% |
| Aggregation | 5M rows | 2-10x | 30-60% |
| Sorting | 10M rows | 2-8x | 20-50% |

*Results may vary based on hardware, data characteristics, and specific operations.*

---

**Happy Benchmarking! 🚀**

For questions or issues, please refer to the troubleshooting section or submit an issue on the project repository.
