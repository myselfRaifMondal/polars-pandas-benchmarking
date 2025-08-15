"""
Pandas-specific Benchmarking Operations

This module contains Pandas-specific implementations of common data processing
operations for performance benchmarking against Polars.

Author: Polars vs Pandas Benchmarking Project
Date: August 2025
"""

import time
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Union, Any
import gc


class PandasBenchmarks:
    """Pandas-specific operations for benchmarking"""
    
    def __init__(self):
        """Initialize Pandas benchmarks"""
        pass
    
    @staticmethod
    def benchmark_read_csv(file_path: str) -> Tuple[pd.DataFrame, float]:
        """
        Benchmark CSV reading with pandas
        
        Parameters:
        -----------
        file_path : str
            Path to the CSV file
        
        Returns:
        --------
        Tuple[pd.DataFrame, float] : (dataframe, execution_time)
        """
        start_time = time.time()
        df = pd.read_csv(file_path)
        end_time = time.time()
        return df, end_time - start_time
    
    @staticmethod
    def benchmark_filtering(df: pd.DataFrame, column: str, value: Any) -> Tuple[pd.DataFrame, float]:
        """
        Benchmark filtering operations
        
        Parameters:
        -----------
        df : pd.DataFrame
            Input dataframe
        column : str
            Column to filter on
        value : Any
            Value to filter for
        
        Returns:
        --------
        Tuple[pd.DataFrame, float] : (filtered_df, execution_time)
        """
        start_time = time.time()
        filtered_df = df[df[column] == value]
        end_time = time.time()
        return filtered_df, end_time - start_time
    
    @staticmethod
    def benchmark_complex_filtering(df: pd.DataFrame, conditions: List[Dict]) -> Tuple[pd.DataFrame, float]:
        """
        Benchmark complex filtering with multiple conditions
        
        Parameters:
        -----------
        df : pd.DataFrame
            Input dataframe
        conditions : List[Dict]
            List of filter conditions [{'column': 'col', 'op': '>', 'value': 100}]
        
        Returns:
        --------
        Tuple[pd.DataFrame, float] : (filtered_df, execution_time)
        """
        start_time = time.time()
        
        mask = pd.Series([True] * len(df), index=df.index)
        
        for condition in conditions:
            col = condition['column']
            op = condition['op']
            value = condition['value']
            
            if op == '==':
                mask = mask & (df[col] == value)
            elif op == '>':
                mask = mask & (df[col] > value)
            elif op == '<':
                mask = mask & (df[col] < value)
            elif op == '>=':
                mask = mask & (df[col] >= value)
            elif op == '<=':
                mask = mask & (df[col] <= value)
            elif op == '!=':
                mask = mask & (df[col] != value)
        
        filtered_df = df[mask]
        end_time = time.time()
        return filtered_df, end_time - start_time
    
    @staticmethod
    def benchmark_aggregation(df: pd.DataFrame, group_col: str, agg_col: str, agg_func: str = 'sum') -> Tuple[pd.Series, float]:
        """
        Benchmark aggregation operations
        
        Parameters:
        -----------
        df : pd.DataFrame
            Input dataframe
        group_col : str
            Column to group by
        agg_col : str
            Column to aggregate
        agg_func : str
            Aggregation function ('sum', 'mean', 'count', 'min', 'max', 'std')
        
        Returns:
        --------
        Tuple[pd.Series, float] : (result, execution_time)
        """
        start_time = time.time()
        
        if agg_func == 'sum':
            result = df.groupby(group_col)[agg_col].sum()
        elif agg_func == 'mean':
            result = df.groupby(group_col)[agg_col].mean()
        elif agg_func == 'count':
            result = df.groupby(group_col)[agg_col].count()
        elif agg_func == 'min':
            result = df.groupby(group_col)[agg_col].min()
        elif agg_func == 'max':
            result = df.groupby(group_col)[agg_col].max()
        elif agg_func == 'std':
            result = df.groupby(group_col)[agg_col].std()
        elif agg_func == 'median':
            result = df.groupby(group_col)[agg_col].median()
        else:
            result = df.groupby(group_col)[agg_col].sum()
        
        end_time = time.time()
        return result, end_time - start_time
    
    @staticmethod
    def benchmark_groupby_multiple(df: pd.DataFrame, group_cols: List[str], agg_dict: Dict[str, Union[str, List[str]]]) -> Tuple[pd.DataFrame, float]:
        """
        Benchmark complex group by operations with multiple aggregations
        
        Parameters:
        -----------
        df : pd.DataFrame
            Input dataframe
        group_cols : List[str]
            Columns to group by
        agg_dict : Dict[str, Union[str, List[str]]]
            Dictionary of column: aggregation_function mappings
        
        Returns:
        --------
        Tuple[pd.DataFrame, float] : (result, execution_time)
        """
        start_time = time.time()
        result = df.groupby(group_cols).agg(agg_dict)
        end_time = time.time()
        return result, end_time - start_time
    
    @staticmethod
    def benchmark_sorting(df: pd.DataFrame, columns: Union[str, List[str]], ascending: Union[bool, List[bool]] = True) -> Tuple[pd.DataFrame, float]:
        """
        Benchmark sorting operations
        
        Parameters:
        -----------
        df : pd.DataFrame
            Input dataframe
        columns : Union[str, List[str]]
            Column(s) to sort by
        ascending : Union[bool, List[bool]]
            Sort order (True for ascending, False for descending)
        
        Returns:
        --------
        Tuple[pd.DataFrame, float] : (sorted_df, execution_time)
        """
        start_time = time.time()
        sorted_df = df.sort_values(by=columns, ascending=ascending)
        end_time = time.time()
        return sorted_df, end_time - start_time
    
    @staticmethod
    def benchmark_join(df1: pd.DataFrame, df2: pd.DataFrame, on_column: str, how: str = 'inner') -> Tuple[pd.DataFrame, float]:
        """
        Benchmark join operations
        
        Parameters:
        -----------
        df1 : pd.DataFrame
            Left dataframe
        df2 : pd.DataFrame
            Right dataframe
        on_column : str
            Column to join on
        how : str
            Join type ('inner', 'left', 'right', 'outer')
        
        Returns:
        --------
        Tuple[pd.DataFrame, float] : (joined_df, execution_time)
        """
        start_time = time.time()
        joined_df = pd.merge(df1, df2, on=on_column, how=how)
        end_time = time.time()
        return joined_df, end_time - start_time
    
    @staticmethod
    def benchmark_string_operations(df: pd.DataFrame, text_column: str, operation: str = 'length') -> Tuple[pd.DataFrame, float]:
        """
        Benchmark string operations
        
        Parameters:
        -----------
        df : pd.DataFrame
            Input dataframe
        text_column : str
            Column containing text data
        operation : str
            String operation ('length', 'upper', 'lower', 'contains', 'replace')
        
        Returns:
        --------
        Tuple[pd.DataFrame, float] : (result, execution_time)
        """
        start_time = time.time()
        
        if operation == 'length':
            result = df.assign(**{f"{text_column}_length": df[text_column].str.len()})
        elif operation == 'upper':
            result = df.assign(**{f"{text_column}_upper": df[text_column].str.upper()})
        elif operation == 'lower':
            result = df.assign(**{f"{text_column}_lower": df[text_column].str.lower()})
        elif operation == 'contains':
            result = df.assign(**{f"{text_column}_contains_test": df[text_column].str.contains("test", na=False)})
        elif operation == 'replace':
            result = df.assign(**{f"{text_column}_replaced": df[text_column].str.replace("old", "new")})
        else:
            result = df
        
        end_time = time.time()
        return result, end_time - start_time
    
    @staticmethod
    def benchmark_null_handling(df: pd.DataFrame, column: str, operation: str = 'drop', fill_value: Any = 0) -> Tuple[pd.DataFrame, float]:
        """
        Benchmark null value handling operations
        
        Parameters:
        -----------
        df : pd.DataFrame
            Input dataframe
        column : str
            Column to perform null operations on
        operation : str
            Null handling operation ('drop', 'fill', 'is_null', 'is_not_null')
        fill_value : Any
            Value to fill nulls with
        
        Returns:
        --------
        Tuple[pd.DataFrame, float] : (result, execution_time)
        """
        start_time = time.time()
        
        if operation == 'drop':
            result = df.dropna(subset=[column])
        elif operation == 'fill':
            result = df.fillna({column: fill_value})
        elif operation == 'is_null':
            result = df.assign(**{f"{column}_is_null": df[column].isna()})
        elif operation == 'is_not_null':
            result = df.assign(**{f"{column}_is_not_null": df[column].notna()})
        else:
            result = df
        
        end_time = time.time()
        return result, end_time - start_time


if __name__ == "__main__":
    # Example usage and testing
    try:
        # Create a test dataset
        data = {
            'id': range(10000),
            'category': ['A', 'B', 'C'] * 3334,
            'value': list(range(10000)),
            'price': [x * 1.5 for x in range(10000)],
            'text': [f'text_{i}' for i in range(10000)]
        }
        
        df = pd.DataFrame(data)
        print(f"Created test DataFrame with shape: {df.shape}")
        
        # Test benchmarks
        benchmarks = PandasBenchmarks()
        
        # Test filtering
        filtered_df, filter_time = benchmarks.benchmark_filtering(df, 'category', 'A')
        print(f"Filtering benchmark: {filter_time:.4f} seconds, {len(filtered_df)} rows")
        
        # Test aggregation
        agg_result, agg_time = benchmarks.benchmark_aggregation(df, 'category', 'value', 'sum')
        print(f"Aggregation benchmark: {agg_time:.4f} seconds, {len(agg_result)} groups")
        
        # Test complex groupby
        agg_dict = {'value': ['sum', 'mean'], 'price': ['min', 'max']}
        groupby_result, groupby_time = benchmarks.benchmark_groupby_multiple(df, ['category'], agg_dict)
        print(f"Complex GroupBy benchmark: {groupby_time:.4f} seconds, {len(groupby_result)} groups")
        
        # Test sorting
        sorted_df, sort_time = benchmarks.benchmark_sorting(df, ['price', 'value'])
        print(f"Sorting benchmark: {sort_time:.4f} seconds")
        
        print("\\n✅ All Pandas benchmarks are working correctly!")
        
    except Exception as e:
        print(f"❌ Error running Pandas benchmarks: {str(e)}")
