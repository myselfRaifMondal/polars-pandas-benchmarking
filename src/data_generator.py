"""
Fixed Data Generator for Polars vs Pandas Benchmarking

This module provides utilities for generating synthetic datasets that are
representative of real-world data processing scenarios.

Author: Polars vs Pandas Benchmarking Project
Date: August 2025
"""

import numpy as np
import pandas as pd
import random
import string
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Union
import gc
import time


class SyntheticDataGenerator:
    """Comprehensive synthetic data generator for benchmarking purposes"""
    
    def __init__(self, seed: int = 42):
        """
        Initialize the data generator with a random seed for reproducibility
        
        Parameters:
        -----------
        seed : int
            Random seed for reproducible data generation
        """
        self.seed = seed
        np.random.seed(seed)
        random.seed(seed)
    
    def generate_dataset(
        self,
        num_rows: int = 1000000,
        num_categories: int = 100,
        with_nulls: bool = True,
        null_percentage: float = 0.05,
        text_length_range: tuple = (10, 100),
        date_range_years: int = 4
    ) -> Dict[str, List]:
        """
        Generate a comprehensive synthetic dataset for benchmarking
        
        Parameters:
        -----------
        num_rows : int
            Number of rows to generate
        num_categories : int
            Number of unique categories for categorical columns
        with_nulls : bool
            Whether to include null values for testing
        null_percentage : float
            Percentage of null values to introduce (0.0-1.0)
        text_length_range : tuple
            Range of text lengths for string columns (min, max)
        date_range_years : int
            Range of years for date generation
        
        Returns:
        --------
        Dict[str, List] : Dictionary containing the generated data
        """
        
        print(f"Generating synthetic dataset with {num_rows:,} rows...")
        start_time = time.time()
        
        # Generate categories for categorical data
        categories = [f"Category_{i:03d}" for i in range(num_categories)]
        regions = ['North', 'South', 'East', 'West', 'Central']
        statuses = ['active', 'inactive', 'pending', 'archived']
        
        # Generate data with proper types
        data = {
            # Integer columns
            'id': list(range(num_rows)),
            'random_int': np.random.randint(0, 1000000, num_rows).tolist(),
            'small_int': np.random.randint(0, 100, num_rows).tolist(),
            
            # Float columns
            'random_float': np.random.randn(num_rows).tolist(),
            'price': np.random.uniform(10.0, 10000.0, num_rows).tolist(),
            'percentage': np.random.uniform(0.0, 100.0, num_rows).tolist(),
            
            # String/categorical columns
            'category': np.random.choice(categories, num_rows).tolist(),
            'status': np.random.choice(statuses, num_rows).tolist(),
            'region': np.random.choice(regions, num_rows).tolist(),
            
            # Date columns - THIS WAS MISSING!
            'date': self._generate_dates(num_rows, date_range_years),
            
            # Boolean column
            'is_active': np.random.choice([True, False], num_rows).tolist(),
        }
        
        # Add text columns (memory-efficient generation)
        data['description'] = self._generate_text_column(num_rows, text_length_range)
        
        # Add null values if requested
        if with_nulls:
            data = self._add_null_values(data, null_percentage)
        
        generation_time = time.time() - start_time
        print(f"Dataset generated in {generation_time:.2f} seconds")
        print(f"Estimated memory usage: {self._estimate_memory_usage(data):.2f} MB")
        
        return data
    
    def _generate_dates(self, num_rows: int, years: int) -> List[datetime]:
        """Generate realistic date columns"""
        base_date = datetime(2020, 1, 1)
        max_days = years * 365
        
        # Generate random days offset from base date
        days_offset = np.random.randint(0, max_days, num_rows)
        
        return [base_date + timedelta(days=int(offset)) for offset in days_offset]
    
    def _generate_text_column(self, num_rows: int, length_range: tuple) -> List[str]:
        """Generate realistic text data with varying lengths"""
        min_len, max_len = length_range
        
        # Common words for more realistic text
        words = [
            'data', 'analysis', 'processing', 'system', 'user', 'product', 'service',
            'management', 'development', 'implementation', 'optimization', 'performance',
            'quality', 'testing', 'production', 'environment', 'configuration', 'monitoring'
        ]
        
        texts = []
        batch_size = min(5000, num_rows)  # Process in smaller batches for memory efficiency
        
        for i in range(0, num_rows, batch_size):
            current_batch_size = min(batch_size, num_rows - i)
            batch_texts = []
            
            for _ in range(current_batch_size):
                length = random.randint(min_len, min(max_len, 50))  # Limit max length for memory
                # Mix words and random characters for realistic variability
                if random.random() < 0.7:  # 70% realistic words
                    num_words = max(1, length // 6)
                    text = ' '.join(random.choices(words, k=num_words))[:length]
                else:  # 30% more random text
                    text = ''.join(random.choices(string.ascii_letters + ' ', k=length))
                
                batch_texts.append(text.strip() or f"text_{i}")
            
            texts.extend(batch_texts)
            
            # Memory cleanup every batch
            if i % (batch_size * 5) == 0:
                gc.collect()
        
        return texts
    
    def _add_null_values(self, data: Dict[str, List], null_percentage: float) -> Dict[str, List]:
        """Add realistic null values to the dataset"""
        num_rows = len(next(iter(data.values())))
        
        # Columns that can have nulls and their likelihood
        nullable_columns = {
            'price': null_percentage,
            'category': null_percentage * 2,  # Categorical data often has more nulls
            'description': null_percentage * 1.5,
        }
        
        for column, null_rate in nullable_columns.items():
            if column in data:
                num_nulls = int(num_rows * null_rate)
                if num_nulls > 0:
                    null_indices = random.sample(range(num_rows), min(num_nulls, num_rows))
                    
                    for idx in null_indices:
                        data[column][idx] = None
        
        return data
    
    def _estimate_memory_usage(self, data: Dict[str, List]) -> float:
        """Estimate memory usage of the generated data in MB"""
        total_size = 0
        
        for column, values in data.items():
            if not values:
                continue
                
            sample_value = next((v for v in values if v is not None), None)
            if sample_value is None:
                continue
            
            # Estimate per-item size based on type
            if isinstance(sample_value, str):
                avg_str_len = sum(len(str(v)) if v is not None else 0 for v in values[:min(1000, len(values))]) / min(1000, len(values))
                item_size = avg_str_len * 2  # Rough estimate for string overhead
            elif isinstance(sample_value, datetime):
                item_size = 8  # datetime64 size
            elif isinstance(sample_value, (int, float)):
                item_size = 8  # 64-bit numbers
            elif isinstance(sample_value, bool):
                item_size = 1
            else:
                item_size = 8  # Default estimate
            
            column_size = len(values) * item_size
            total_size += column_size
        
        return total_size / (1024 * 1024)  # Convert to MB


def generate_synthetic_dataset(
    num_rows: int = 1000000,
    num_categories: int = 100,
    with_nulls: bool = True,
    **kwargs
) -> Dict[str, List]:
    """
    Convenience function for generating synthetic datasets
    
    Parameters:
    -----------
    num_rows : int
        Number of rows to generate
    num_categories : int
        Number of unique categories for categorical columns
    with_nulls : bool
        Whether to include null values for testing
    **kwargs : additional arguments passed to SyntheticDataGenerator.generate_dataset
    
    Returns:
    --------
    Dict[str, List] : Dictionary containing the generated data
    """
    generator = SyntheticDataGenerator()
    return generator.generate_dataset(
        num_rows=num_rows,
        num_categories=num_categories,
        with_nulls=with_nulls,
        **kwargs
    )


if __name__ == "__main__":
    # Example usage
    print("Generating sample dataset...")
    
    # Generate a small test dataset
    data = generate_synthetic_dataset(
        num_rows=1000,
        num_categories=5,
        with_nulls=True
    )
    
    # Convert to DataFrame for inspection
    df = pd.DataFrame(data)
    
    print(f"\\nDataset shape: {df.shape}")
    print(f"Memory usage: {df.memory_usage(deep=True).sum() / 1024 / 1024:.2f} MB")
    print("\\nColumn info:")
    for col in df.columns:
        print(f"  {col:15} | {str(df[col].dtype):15} | {df[col].isna().sum():4} nulls")
    
    print("\\nFirst few rows:")
    print(df.head())
    
    print("\\n✅ Data generator working correctly!")
