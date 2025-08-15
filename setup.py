#!/usr/bin/env python3
"""
Setup Script for Polars vs Pandas Benchmarking Project

This script sets up the complete environment and validates the installation.

Usage:
    python setup.py

Author: Polars Benchmarking Project  
Date: August 2025
"""

import os
import sys
import subprocess
import importlib
from pathlib import Path


class ProjectSetup:
    """Setup and validation for the benchmarking project"""
    
    def __init__(self):
        self.project_root = Path.cwd()
        self.required_packages = [
            'pandas>=2.0.0',
            'numpy>=1.24.0', 
            'polars[all]>=1.0.0',
            'psutil>=5.9.0',
            'memory-profiler>=0.61.0',
            'matplotlib>=3.7.0',
            'seaborn>=0.12.0',
            'jupyter>=1.0.0'
        ]
        
    def create_directory_structure(self):
        """Create the project directory structure"""
        directories = [
            'src',
            'data/generated',
            'results/benchmarks', 
            'notebooks',
            'scripts',
            'tests'
        ]
        
        print("📁 Creating project directory structure...")
        
        for directory in directories:
            dir_path = self.project_root / directory
            dir_path.mkdir(parents=True, exist_ok=True)
            print(f"   ✅ {directory}/")
            
        print("   🎯 Directory structure created successfully!")
        
    def install_dependencies(self, upgrade=False):
        """Install required Python packages"""
        print("📦 Installing Python dependencies...")
        
        for package in self.required_packages:
            try:
                cmd = [sys.executable, '-m', 'pip', 'install']
                if upgrade:
                    cmd.append('--upgrade')
                cmd.append(package)
                
                print(f"   Installing {package}...")
                result = subprocess.run(
                    cmd, 
                    capture_output=True, 
                    text=True, 
                    check=True
                )
                print(f"   ✅ {package} installed successfully")
                
            except subprocess.CalledProcessError as e:
                print(f"   ❌ Failed to install {package}")
                print(f"      Error: {e.stderr}")
                
                # Try alternative for Polars if main installation fails
                if 'polars' in package.lower():
                    try:
                        print(f"   🔄 Trying legacy CPU version...")
                        subprocess.run([
                            sys.executable, '-m', 'pip', 'install', 'polars-lts-cpu'
                        ], check=True)
                        print(f"   ✅ polars-lts-cpu installed successfully")
                    except subprocess.CalledProcessError:
                        print(f"   ❌ Failed to install polars-lts-cpu as well")
        
        print("   🎯 Dependencies installation completed!")
        
    def validate_installation(self):
        """Validate that all required packages are properly installed"""
        print("🔍 Validating installation...")
        
        validation_results = {}
        
        # Core packages
        packages_to_test = {
            'pandas': 'pd',
            'numpy': 'np', 
            'polars': 'pl',
            'psutil': 'psutil',
            'matplotlib': 'plt',
            'seaborn': 'sns'
        }
        
        for package_name, alias in packages_to_test.items():
            try:
                if package_name == 'matplotlib':
                    import matplotlib.pyplot as plt
                    version = plt.matplotlib.__version__
                elif package_name == 'seaborn':
                    import seaborn as sns
                    version = sns.__version__
                else:
                    module = importlib.import_module(package_name)
                    version = getattr(module, '__version__', 'Unknown')
                
                validation_results[package_name] = {
                    'installed': True,
                    'version': version
                }
                print(f"   ✅ {package_name} {version}")
                
            except ImportError as e:
                validation_results[package_name] = {
                    'installed': False,
                    'error': str(e)
                }
                print(f"   ❌ {package_name} - Not installed or import failed")
        
        return validation_results
    
    def create_sample_files(self):
        """Create sample configuration and test files"""
        print("📄 Creating sample files...")
        
        # Sample benchmark configuration
        config_content = """# Benchmark Configuration
# Modify these settings to customize your benchmarks

# Dataset sizes to test
DATASET_SIZES = [10000, 50000, 100000, 500000]

# Number of categories for categorical data
CATEGORY_COUNTS = [10, 50, 100]

# Operations to benchmark
OPERATIONS = [
    'filtering',
    'aggregation', 
    'groupby_multiple',
    'sorting',
    'string_operations',
    'null_handling'
]

# Number of iterations for statistical reliability
BENCHMARK_ITERATIONS = 3

# Memory profiling settings
ENABLE_MEMORY_PROFILING = True

# Output settings
SAVE_RESULTS = True
RESULTS_FORMAT = 'csv'  # 'csv', 'json', 'parquet'
GENERATE_PLOTS = True
"""
        
        config_path = self.project_root / 'config.py'
        with open(config_path, 'w') as f:
            f.write(config_content)
        print(f"   ✅ config.py")
        
        # Sample test script
        test_content = """#!/usr/bin/env python3
\"\"\"
Quick Test Script for Polars vs Pandas Benchmarking

Run this to verify your setup is working correctly.
\"\"\"

from src.data_generator import generate_synthetic_dataset
from src.benchmark_runner import ComprehensiveBenchmarkRunner
import pandas as pd

def main():
    print("🧪 Running quick benchmark test...")
    
    # Generate small test dataset
    data = generate_synthetic_dataset(num_rows=5000, num_categories=5)
    df = pd.DataFrame(data)
    
    print(f"   Generated test dataset: {df.shape}")
    
    # Run quick benchmark
    runner = ComprehensiveBenchmarkRunner(verbose=True)
    results = runner.run_comprehensive_benchmark(
        datasets={'test': df},
        operations=['filtering', 'aggregation'],
        iterations=1
    )
    
    print(f"\\n✅ Test completed successfully!")
    print(f"📊 Results: {len(results)} benchmark runs")
    
if __name__ == "__main__":
    main()
"""
        
        test_path = self.project_root / 'quick_test.py'
        with open(test_path, 'w') as f:
            f.write(test_content)
        print(f"   ✅ quick_test.py")
        
        # Jupyter notebook template
        notebook_content = """{
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "# Polars vs Pandas Benchmarking Analysis\\n",
    "\\n",
    "This notebook provides interactive analysis of benchmark results."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "source": [
    "import pandas as pd\\n",
    "import polars as pl\\n",
    "import numpy as np\\n",
    "import matplotlib.pyplot as plt\\n",
    "import seaborn as sns\\n",
    "\\n",
    "from src.data_generator import generate_synthetic_dataset\\n",
    "from src.benchmark_runner import ComprehensiveBenchmarkRunner\\n",
    "\\n",
    "# Set up plotting\\n",
    "plt.style.use('seaborn-v0_8')\\n",
    "sns.set_palette('husl')"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## Generate Test Data"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "source": [
    "# Generate synthetic datasets of different sizes\\n",
    "datasets = {}\\n",
    "\\n",
    "sizes = [10000, 50000, 100000]\\n",
    "for size in sizes:\\n",
    "    data = generate_synthetic_dataset(num_rows=size, num_categories=20)\\n",
    "    datasets[f'dataset_{size}'] = pd.DataFrame(data)\\n",
    "    print(f'Created dataset with {size:,} rows')"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## Run Benchmarks"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "source": [
    "# Run comprehensive benchmarks\\n",
    "runner = ComprehensiveBenchmarkRunner(verbose=True)\\n",
    "\\n",
    "results = runner.run_comprehensive_benchmark(\\n",
    "    datasets=datasets,\\n",
    "    operations=['filtering', 'aggregation', 'groupby_multiple', 'sorting'],\\n",
    "    iterations=3,\\n",
    "    include_lazy=True\\n",
    ")"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## Analyze Results"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "source": [
    "# Basic statistics\\n",
    "print('Benchmark Results Summary:')\\n",
    "print(results.groupby(['library', 'evaluation'])['execution_time_seconds'].describe())"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "source": [
    "# Performance comparison plot\\n",
    "plt.figure(figsize=(12, 8))\\n",
    "\\n",
    "# Average execution time by operation\\n",
    "avg_results = results.groupby(['operation', 'library', 'evaluation'])['execution_time_seconds'].mean().reset_index()\\n",
    "\\n",
    "sns.barplot(data=avg_results, x='operation', y='execution_time_seconds', \\n",
    "            hue='library', dodge=True)\\n",
    "plt.xticks(rotation=45)\\n",
    "plt.title('Average Execution Time by Operation')\\n",
    "plt.ylabel('Execution Time (seconds)')\\n",
    "plt.tight_layout()\\n",
    "plt.show()"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "source": [
    "# Memory usage comparison\\n",
    "plt.figure(figsize=(12, 6))\\n",
    "\\n",
    "avg_memory = results.groupby(['operation', 'library'])['peak_memory_mb'].mean().reset_index()\\n",
    "\\n",
    "sns.barplot(data=avg_memory, x='operation', y='peak_memory_mb', hue='library')\\n",
    "plt.xticks(rotation=45)\\n",
    "plt.title('Average Peak Memory Usage by Operation')\\n",
    "plt.ylabel('Peak Memory (MB)')\\n",
    "plt.tight_layout()\\n",
    "plt.show()"
   ]
  }
 ],
 "metadata": {
  "kernelspec": {
   "display_name": "Python 3",
   "language": "python",
   "name": "python3"
  },
  "language_info": {
   "codemirror_mode": {
    "name": "ipython",
    "version": 3
   },
   "file_extension": ".py",
   "name": "python",
   "nbconvert_exporter": "python",
   "pygments_lexer": "ipython3",
   "version": "3.8.0"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 4
}"""
        
        notebook_path = self.project_root / 'notebooks' / 'benchmark_analysis.ipynb'
        with open(notebook_path, 'w') as f:
            f.write(notebook_content)
        print(f"   ✅ notebooks/benchmark_analysis.ipynb")
        
        print("   🎯 Sample files created successfully!")
        
    def generate_final_report(self, validation_results):
        """Generate a final setup report"""
        print("\\n" + "="*80)
        print("🎉 SETUP COMPLETED!")
        print("="*80)
        
        print(f"\\n📁 Project Structure:")
        for root, dirs, files in os.walk(self.project_root):
            level = root.replace(str(self.project_root), '').count(os.sep)
            indent = ' ' * 2 * level
            print(f"{indent}{os.path.basename(root)}/")
            subindent = ' ' * 2 * (level + 1)
            for file in files:
                if not file.startswith('.'):
                    print(f"{subindent}{file}")
        
        print(f"\\n📦 Installed Packages:")
        for package, info in validation_results.items():
            if info['installed']:
                print(f"   ✅ {package:15} {info['version']}")
            else:
                print(f"   ❌ {package:15} Not installed")
        
        print(f"\\n🚀 Next Steps:")
        print(f"   1. Run quick test: python quick_test.py")
        print(f"   2. Start Jupyter: jupyter notebook notebooks/benchmark_analysis.ipynb")  
        print(f"   3. Customize config: edit config.py")
        print(f"   4. Run full benchmarks: python -m src.benchmark_runner")
        
        print(f"\\n📚 Documentation:")
        print(f"   - README.md: Complete project documentation")
        print(f"   - requirements.txt: All package dependencies")
        print(f"   - src/: Core benchmarking modules")
        print(f"   - notebooks/: Jupyter analysis notebooks")
        
        print(f"\\n✅ Setup Complete! Happy Benchmarking! 🚀")


def main():
    """Main setup function"""
    print("🔧 Polars vs Pandas Benchmarking Project Setup")
    print("=" * 60)
    
    setup = ProjectSetup()
    
    try:
        # Create directory structure
        setup.create_directory_structure()
        
        # Install dependencies
        print(f"\\n❓ Install Python dependencies? (y/n): ", end='')
        if input().lower().strip() in ['y', 'yes', '']:
            setup.install_dependencies()
        else:
            print("   ⏭️  Skipping dependency installation")
        
        # Validate installation
        validation_results = setup.validate_installation()
        
        # Create sample files
        setup.create_sample_files()
        
        # Generate final report
        setup.generate_final_report(validation_results)
        
    except KeyboardInterrupt:
        print("\\n\\n⚠️  Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\\n\\n❌ Setup failed with error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
