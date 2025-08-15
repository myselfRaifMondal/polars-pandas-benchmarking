"""
Polars-specific Benchmarking Operations

This module contains Polars-specific implementations of common data processing
operations for performance benchmarking against Pandas.

Author: Polars vs Pandas Benchmarking Project
Date: August 2025
"""

import time
import polars as pl
from typing import Dict, List, Tuple, Union, Any
import gc


class PolarsBenchmarks:
    """Polars-specific operations for benchmarking"""
    
    def __init__(self):
        """Initialize Polars benchmarks with optimized settings"""
        # Enable streaming engine for better memory efficiency
        try:
            pl.Config.set_streaming_chunk_size(10000)
            pl.Config.set_table_width(None)
        except (AttributeError, Exception):
            # Fallback for older Polars versions or configuration issues
            pass
    
    @staticmethod
    def benchmark_read_csv(file_path: str, lazy: bool = False) -> Tuple[Union[pl.DataFrame, pl.LazyFrame], float]:
        """
        Benchmark CSV reading with Polars
        
        Parameters:
        -----------
        file_path : str
            Path to the CSV file
        lazy : bool
            Whether to use lazy loading
        
        Returns:
        --------
        Tuple[Union[pl.DataFrame, pl.LazyFrame], float] : (dataframe, execution_time)
        """
        start_time = time.time()
        
        if lazy:
            df = pl.scan_csv(file_path)
        else:
            df = pl.read_csv(file_path)
        
        end_time = time.time()
        return df, end_time - start_time
    
    @staticmethod
    def benchmark_filtering(
        df: Union[pl.DataFrame, pl.LazyFrame], 
        column: str, 
        value: Any,
        lazy: bool = False
    ) -> Tuple[Union[pl.DataFrame, pl.LazyFrame], float]:
        """
        Benchmark filtering operations
        
        Parameters:
        -----------
        df : pl.DataFrame or pl.LazyFrame
            Input dataframe
        column : str
            Column to filter on
        value : Any
            Value to filter for
        lazy : bool
            Whether to use lazy evaluation
        
        Returns:
        --------
        Tuple[Union[pl.DataFrame, pl.LazyFrame], float] : (filtered_df, execution_time)
        """
        start_time = time.time()
        
        filtered_df = df.filter(pl.col(column) == value)
        
        if not lazy and isinstance(filtered_df, pl.LazyFrame):
            filtered_df = filtered_df.collect()
        
        end_time = time.time()
        return filtered_df, end_time - start_time
    
    @staticmethod
    def benchmark_complex_filtering(
        df: Union[pl.DataFrame, pl.LazyFrame],
        conditions: List[Dict],
        lazy: bool = False
    ) -> Tuple[Union[pl.DataFrame, pl.LazyFrame], float]:
        """
        Benchmark complex filtering with multiple conditions
        
        Parameters:
        -----------
        df : pl.DataFrame or pl.LazyFrame
            Input dataframe
        conditions : List[Dict]
            List of filter conditions [{'column': 'col', 'op': '>', 'value': 100}]
        lazy : bool
            Whether to use lazy evaluation
        
        Returns:
        --------
        Tuple[Union[pl.DataFrame, pl.LazyFrame], float] : (filtered_df, execution_time)
        """
        start_time = time.time()
        
        filter_expr = None
        for condition in conditions:
            col = condition['column']
            op = condition['op']
            value = condition['value']
            
            if op == '==':
                cond = pl.col(col) == value
            elif op == '>':
                cond = pl.col(col) > value
            elif op == '<':
                cond = pl.col(col) < value
            elif op == '>=':
                cond = pl.col(col) >= value
            elif op == '<=':
                cond = pl.col(col) <= value
            elif op == '!=':
                cond = pl.col(col) != value
            else:
                continue
            
            if filter_expr is None:
                filter_expr = cond
            else:
                filter_expr = filter_expr & cond
        
        if filter_expr is not None:
            filtered_df = df.filter(filter_expr)
        else:
            filtered_df = df
        
        if not lazy and isinstance(filtered_df, pl.LazyFrame):
            filtered_df = filtered_df.collect()
        
        end_time = time.time()
        return filtered_df, end_time - start_time
    
    @staticmethod
    def benchmark_aggregation(
        df: Union[pl.DataFrame, pl.LazyFrame], 
        group_col: str, 
        agg_col: str, 
        agg_func: str = 'sum',
        lazy: bool = False
    ) -> Tuple[Union[pl.DataFrame, pl.LazyFrame], float]:
        """
        Benchmark aggregation operations
        
        Parameters:
        -----------
        df : pl.DataFrame or pl.LazyFrame
            Input dataframe
        group_col : str
            Column to group by
        agg_col : str
            Column to aggregate
        agg_func : str
            Aggregation function ('sum', 'mean', 'count', 'min', 'max', 'std')
        lazy : bool
            Whether to use lazy evaluation
        
        Returns:
        --------
        Tuple[Union[pl.DataFrame, pl.LazyFrame], float] : (result, execution_time)
        """
        start_time = time.time()
        
        if agg_func == 'sum':
            result = df.group_by(group_col).agg(pl.col(agg_col).sum())
        elif agg_func == 'mean':
            result = df.group_by(group_col).agg(pl.col(agg_col).mean())
        elif agg_func == 'count':
            result = df.group_by(group_col).agg(pl.col(agg_col).count())
        elif agg_func == 'min':
            result = df.group_by(group_col).agg(pl.col(agg_col).min())
        elif agg_func == 'max':
            result = df.group_by(group_col).agg(pl.col(agg_col).max())
        elif agg_func == 'std':
            result = df.group_by(group_col).agg(pl.col(agg_col).std())
        elif agg_func == 'median':
            result = df.group_by(group_col).agg(pl.col(agg_col).median())
        else:
            result = df.group_by(group_col).agg(pl.col(agg_col).sum())
        
        if not lazy and isinstance(result, pl.LazyFrame):
            result = result.collect()
        
        end_time = time.time()
        return result, end_time - start_time
    
    @staticmethod
    def benchmark_groupby_multiple(
        df: Union[pl.DataFrame, pl.LazyFrame], 
        group_cols: List[str], 
        agg_dict: Dict[str, Union[str, List[str]]],
        lazy: bool = False
    ) -> Tuple[Union[pl.DataFrame, pl.LazyFrame], float]:
        """
        Benchmark complex group by operations with multiple aggregations
        
        Parameters:
        -----------
        df : pl.DataFrame or pl.LazyFrame
            Input dataframe
        group_cols : List[str]
            Columns to group by
        agg_dict : Dict[str, Union[str, List[str]]]
            Dictionary of column: aggregation_function mappings
        lazy : bool
            Whether to use lazy evaluation
        
        Returns:
        --------
        Tuple[Union[pl.DataFrame, pl.LazyFrame], float] : (result, execution_time)
        """
        start_time = time.time()
        
        agg_exprs = []
        
        for col, funcs in agg_dict.items():
            if isinstance(funcs, str):
                funcs = [funcs]
            
            for func in funcs:
                if func == 'sum':
                    agg_exprs.append(pl.col(col).sum().alias(f"{col}_{func}"))
                elif func == 'mean':
                    agg_exprs.append(pl.col(col).mean().alias(f"{col}_{func}"))
                elif func == 'count':
                    agg_exprs.append(pl.col(col).count().alias(f"{col}_{func}"))
                elif func == 'min':
                    agg_exprs.append(pl.col(col).min().alias(f"{col}_{func}"))
                elif func == 'max':
                    agg_exprs.append(pl.col(col).max().alias(f"{col}_{func}"))
                elif func == 'std':
                    agg_exprs.append(pl.col(col).std().alias(f"{col}_{func}"))
                elif func == 'median':
                    agg_exprs.append(pl.col(col).median().alias(f"{col}_{func}"))
        
        if agg_exprs:
            result = df.group_by(group_cols).agg(agg_exprs)
        else:
            result = df.group_by(group_cols).agg(pl.count())
        
        if not lazy and isinstance(result, pl.LazyFrame):
            result = result.collect()
        
        end_time = time.time()
        return result, end_time - start_time
    
    @staticmethod
    def benchmark_sorting(
        df: Union[pl.DataFrame, pl.LazyFrame], 
        columns: Union[str, List[str]], 
        ascending: Union[bool, List[bool]] = True,
        lazy: bool = False
    ) -> Tuple[Union[pl.DataFrame, pl.LazyFrame], float]:
        """
        Benchmark sorting operations
        
        Parameters:
        -----------
        df : pl.DataFrame or pl.LazyFrame
            Input dataframe
        columns : Union[str, List[str]]
            Column(s) to sort by
        ascending : Union[bool, List[bool]]
            Sort order (True for ascending, False for descending)
        lazy : bool
            Whether to use lazy evaluation
        
        Returns:
        --------
        Tuple[Union[pl.DataFrame, pl.LazyFrame], float] : (sorted_df, execution_time)
        """
        start_time = time.time()
        
        if isinstance(columns, str):
            columns = [columns]
        
        if isinstance(ascending, bool):
            ascending = [ascending] * len(columns)
        
        sorted_df = df.sort(columns, descending=[not asc for asc in ascending])
        
        if not lazy and isinstance(sorted_df, pl.LazyFrame):
            sorted_df = sorted_df.collect()
        
        end_time = time.time()
        return sorted_df, end_time - start_time
    
    @staticmethod
    def benchmark_join(
        df1: Union[pl.DataFrame, pl.LazyFrame], 
        df2: Union[pl.DataFrame, pl.LazyFrame], 
        on_column: str,
        how: str = 'inner',
        lazy: bool = False
    ) -> Tuple[Union[pl.DataFrame, pl.LazyFrame], float]:
        """
        Benchmark join operations
        
        Parameters:
        -----------
        df1 : pl.DataFrame or pl.LazyFrame
            Left dataframe
        df2 : pl.DataFrame or pl.LazyFrame
            Right dataframe
        on_column : str
            Column to join on
        how : str
            Join type ('inner', 'left', 'outer')
        lazy : bool
            Whether to use lazy evaluation
        
        Returns:
        --------
        Tuple[Union[pl.DataFrame, pl.LazyFrame], float] : (joined_df, execution_time)
        """
        start_time = time.time()
        
        joined_df = df1.join(df2, on=on_column, how=how)
        
        if not lazy and isinstance(joined_df, pl.LazyFrame):
            joined_df = joined_df.collect()
        
        end_time = time.time()
        return joined_df, end_time - start_time
    
    @staticmethod
    def benchmark_string_operations(
        df: Union[pl.DataFrame, pl.LazyFrame],
        text_column: str,
        operation: str = 'length',
        lazy: bool = False
    ) -> Tuple[Union[pl.DataFrame, pl.LazyFrame], float]:
        """
        Benchmark string operations
        
        Parameters:
        -----------
        df : pl.DataFrame or pl.LazyFrame
            Input dataframe
        text_column : str
            Column containing text data
        operation : str
            String operation ('length', 'upper', 'lower', 'contains', 'replace')
        lazy : bool
            Whether to use lazy evaluation
        
        Returns:
        --------
        Tuple[Union[pl.DataFrame, pl.LazyFrame], float] : (result, execution_time)
        """
        start_time = time.time()
        
        if operation == 'length':
            result = df.with_columns(
                pl.col(text_column).str.len_chars().alias(f"{text_column}_length")
            )
        elif operation == 'upper':
            result = df.with_columns(
                pl.col(text_column).str.to_uppercase().alias(f"{text_column}_upper")
            )
        elif operation == 'lower':
            result = df.with_columns(
                pl.col(text_column).str.to_lowercase().alias(f"{text_column}_lower")
            )
        elif operation == 'contains':
            result = df.with_columns(
                pl.col(text_column).str.contains("test").alias(f"{text_column}_contains_test")
            )
        elif operation == 'replace':
            result = df.with_columns(
                pl.col(text_column).str.replace("old", "new").alias(f"{text_column}_replaced")
            )
        else:
            result = df  # No operation for unknown function
        
        if not lazy and isinstance(result, pl.LazyFrame):
            result = result.collect()
        
        end_time = time.time()
        return result, end_time - start_time
    
    @staticmethod
    def benchmark_null_handling(
        df: Union[pl.DataFrame, pl.LazyFrame],
        column: str,
        operation: str = 'drop',
        fill_value: Any = 0,
        lazy: bool = False
    ) -> Tuple[Union[pl.DataFrame, pl.LazyFrame], float]:
        """
        Benchmark null value handling operations
        
        Parameters:
        -----------
        df : pl.DataFrame or pl.LazyFrame
            Input dataframe
        column : str
            Column to perform null operations on
        operation : str
            Null handling operation ('drop', 'fill', 'is_null', 'is_not_null')
        fill_value : Any
            Value to fill nulls with
        lazy : bool
            Whether to use lazy evaluation
        
        Returns:
        --------
        Tuple[Union[pl.DataFrame, pl.LazyFrame], float] : (result, execution_time)
        """
        start_time = time.time()
        
        if operation == 'drop':
            result = df.drop_nulls(subset=[column])
        elif operation == 'fill':
            result = df.with_columns(
                pl.col(column).fill_null(fill_value)
            )
        elif operation == 'is_null':
            result = df.with_columns(
                pl.col(column).is_null().alias(f"{column}_is_null")
            )
        elif operation == 'is_not_null':
            result = df.with_columns(
                pl.col(column).is_not_null().alias(f"{column}_is_not_null")
            )
        else:
            result = df  # No operation for unknown function
        
        if not lazy and isinstance(result, pl.LazyFrame):
            result = result.collect()
        
        end_time = time.time()
        return result, end_time - start_time


if __name__ == "__main__":
    # Example usage and testing
    try:
        # Create a test dataset
        data = {
            'id': range(1000),
            'category': ['A', 'B', 'C'] * 334,
            'value': list(range(1000)),
            'price': [x * 1.5 for x in range(1000)],
            'text': [f'text_{i}' for i in range(1000)]
        }
        
        df = pl.DataFrame(data)
        print(f"Created test DataFrame with shape: {df.shape}")
        
        # Test benchmarks
        benchmarks = PolarsBenchmarks()
        
        # Test filtering
        filtered_df, filter_time = benchmarks.benchmark_filtering(df, 'category', 'A')
        print(f"Filtering benchmark: {filter_time:.4f} seconds, {len(filtered_df)} rows")
        
        # Test aggregation
        agg_result, agg_time = benchmarks.benchmark_aggregation(df, 'category', 'value', 'sum')
        print(f"Aggregation benchmark: {agg_time:.4f} seconds, {len(agg_result)} groups")
        
        # Test complex groupby
        agg_dict = {'value': ['sum', 'mean'], 'price': ['min', 'max']}
        groupby_result, groupby_time = benchmarks.benchmark_groupby_multiple(
            df, ['category'], agg_dict
        )
        print(f"Complex GroupBy benchmark: {groupby_time:.4f} seconds, {len(groupby_result)} groups")
        
        # Test sorting
        sorted_df, sort_time = benchmarks.benchmark_sorting(df, ['price', 'value'])
        print(f"Sorting benchmark: {sort_time:.4f} seconds")
        
        print("\\n✅ All Polars benchmarks are working correctly!")
        
    except ImportError:
        print("❌ Polars is not installed. Please install with: pip install polars")
    except Exception as e:
        print(f"❌ Error running Polars benchmarks: {str(e)}")
