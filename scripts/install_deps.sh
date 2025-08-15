#!/bin/bash
# Dependency Installation Script for Polars vs Pandas Benchmarking
# This script installs all required dependencies for the benchmarking framework

echo "📦 Installing Polars vs Pandas Benchmarking Dependencies"
echo "========================================================="

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed"
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"

# Upgrade pip
echo "🔧 Upgrading pip..."
python3 -m pip install --upgrade pip

# Install core dependencies
echo "📦 Installing core dependencies..."
python3 -m pip install pandas>=2.0.0 numpy>=1.24.0 psutil>=5.9.0

# Try to install Polars
echo "⚡ Installing Polars..."
if python3 -m pip install "polars[all]>=1.0.0"; then
    echo "✅ Polars installed successfully"
else
    echo "⚠️  Standard Polars installation failed, trying legacy CPU version..."
    if python3 -m pip install polars-lts-cpu>=1.0.0; then
        echo "✅ Polars (legacy CPU) installed successfully"
    else
        echo "❌ Polars installation failed - you can continue without it"
    fi
fi

# Install visualization and notebook dependencies
echo "📊 Installing visualization dependencies..."
python3 -m pip install matplotlib>=3.7.0 seaborn>=0.12.0 plotly>=5.15.0

echo "📓 Installing Jupyter notebook..."
python3 -m pip install jupyter>=1.0.0 notebook>=7.0.0 ipykernel>=6.25.0

# Install development dependencies
echo "🧪 Installing development dependencies..."
python3 -m pip install pytest>=7.4.0 pytest-benchmark>=4.0.0

# Install additional data format support
echo "📄 Installing data format support..."
python3 -m pip install pyarrow>=13.0.0 openpyxl>=3.1.0

echo ""
echo "========================================================="
echo "✅ DEPENDENCY INSTALLATION COMPLETED"
echo "========================================================="
echo ""
echo "🔍 Verifying installation..."

# Verify installations
python3 -c "
import sys
try:
    import pandas as pd
    print(f'✅ Pandas {pd.__version__}')
except ImportError:
    print('❌ Pandas not found')
    
try:
    import numpy as np
    print(f'✅ NumPy {np.__version__}')
except ImportError:
    print('❌ NumPy not found')
    
try:
    import polars as pl
    print(f'✅ Polars {pl.__version__}')
except ImportError:
    print('⚠️  Polars not found (optional)')
    
try:
    import psutil
    print(f'✅ Psutil {psutil.__version__}')
except ImportError:
    print('❌ Psutil not found')

try:
    import matplotlib
    print(f'✅ Matplotlib {matplotlib.__version__}')
except ImportError:
    print('❌ Matplotlib not found')
"

echo ""
echo "🚀 Ready to run benchmarks!"
echo "   Quick test: python quick_test.py"
echo "   Full benchmarks: python scripts/run_benchmarks.py"
