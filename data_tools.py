import pandas as pd
import numpy as np

def calculate_average(df, column_name):
    """Calculates the average of a specified numerical column."""
    if column_name not in df.columns:
        return f"Error: Column '{column_name}' not found in the DataFrame."
    if not pd.api.types.is_numeric_dtype(df[column_name]):
        return f"Error: Column '{column_name}' is not numeric. Cannot calculate average."
    try:
        avg_value = df[column_name].mean()
        return f"The average of '{column_name}' is: {avg_value:.2f}"
    except Exception as e:
        return f"Error calculating average for '{column_name}': {e}"

def find_median_by_group(df, column_name, group_by_column):
    """Calculates the median of a numerical column, grouped by another column."""
    if column_name not in df.columns:
        return f"Error: Column '{column_name}' not found."
    if group_by_column not in df.columns:
        return f"Error: Group by column '{group_by_column}' not found."
    if not pd.api.types.is_numeric_dtype(df[column_name]):
        return f"Error: Column '{column_name}' is not numeric. Cannot calculate median."

    try:
        median_values = df.groupby(group_by_column)[column_name].median().to_string()
        return f"Median of '{column_name}' by '{group_by_column}':\n{median_values}"
    except Exception as e:
        return f"Error calculating median by group for '{column_name}' and '{group_by_column}': {e}"

def summarize_dataframe(df):
    """Provides a high-level summary of the DataFrame (info, describe)."""
    if df.empty:
        return "DataFrame is empty."

    # Capture info output using a buffer
    import io
    buffer = io.StringIO()
    df.info(verbose=True, buf=buffer, show_counts=True)
    info_str = buffer.getvalue()

    summary = "DataFrame Info:\n"
    summary += info_str
    summary += "\n\nDataFrame Description (numerical columns):\n"
    summary += df.describe().to_string()
    summary += "\n\nDataFrame Description (categorical/object columns):\n"
    summary += df.describe(include='object').to_string()

    return summary

def identify_outliers_iqr(df, column_name):
    """Identifies outliers in a numerical column using the IQR method."""
    if column_name not in df.columns:
        return f"Error: Column '{column_name}' not found in the DataFrame."
    if not pd.api.types.is_numeric_dtype(df[column_name]):
        return f"Error: Column '{column_name}' is not numeric. Outlier detection requires numerical data."

    Q1 = df[column_name].quantile(0.25)
    Q3 = df[column_name].quantile(0.75)
    IQR = Q3 - Q1
    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR

    outliers = df[(df[column_name] < lower_bound) | (df[column_name] > upper_bound)]

    if outliers.empty:
        return f"No outliers detected in '{column_name}' using the IQR method."
    else:
        return f"Outliers detected in '{column_name}' using IQR method:\n{outliers.to_string()}\n(Lower Bound: {lower_bound:.2f}, Upper Bound: {upper_bound:.2f})"

def filter_and_calculate_average(df, target_column, filter_conditions):
    """
    Filters the DataFrame based on conditions and calculates the average of a target column.
    
    Args:
        df: DataFrame to analyze
        target_column: Column to calculate average for
        filter_conditions: Dict of {column_name: value} pairs for filtering
        
    Example: filter_conditions = {"gender": "Male", "membership_type": "VIP"}
    """
    if target_column not in df.columns:
        return f"Error: Target column '{target_column}' not found in the DataFrame."
    
    if not pd.api.types.is_numeric_dtype(df[target_column]):
        return f"Error: Target column '{target_column}' is not numeric. Cannot calculate average."
    
    try:
        # Start with the full dataframe
        filtered_df = df.copy()
        
        # Apply each filter condition
        filter_description = []
        for column, value in filter_conditions.items():
            if column not in df.columns:
                return f"Error: Filter column '{column}' not found in the DataFrame."
            
            filtered_df = filtered_df[filtered_df[column] == value]
            filter_description.append(f"{column} = '{value}'")
        
        if filtered_df.empty:
            conditions_str = " AND ".join(filter_description)
            return f"No data found matching the conditions: {conditions_str}"
        
        avg_value = filtered_df[target_column].mean()
        conditions_str = " AND ".join(filter_description)
        
        return f"Average of '{target_column}' for records where {conditions_str}: {avg_value:.2f} (based on {len(filtered_df)} records)"
        
    except Exception as e:
        return f"Error in filter_and_calculate_average: {e}"

def filter_and_get_statistics(df, target_column, filter_conditions):
    """
    Filters the DataFrame and provides comprehensive statistics for the target column.
    
    Args:
        df: DataFrame to analyze
        target_column: Column to get statistics for
        filter_conditions: Dict of {column_name: value} pairs for filtering
    """
    if target_column not in df.columns:
        return f"Error: Target column '{target_column}' not found in the DataFrame."
    
    if not pd.api.types.is_numeric_dtype(df[target_column]):
        return f"Error: Target column '{target_column}' is not numeric. Cannot calculate statistics."
    
    try:
        # Start with the full dataframe
        filtered_df = df.copy()
        
        # Apply each filter condition
        filter_description = []
        for column, value in filter_conditions.items():
            if column not in df.columns:
                return f"Error: Filter column '{column}' not found in the DataFrame."
            
            filtered_df = filtered_df[filtered_df[column] == value]
            filter_description.append(f"{column} = '{value}'")
        
        if filtered_df.empty:
            conditions_str = " AND ".join(filter_description)
            return f"No data found matching the conditions: {conditions_str}"
        
        # Calculate comprehensive statistics
        stats = filtered_df[target_column].describe()
        conditions_str = " AND ".join(filter_description)
        
        result = f"Statistics for '{target_column}' where {conditions_str}:\n"
        result += f"Count: {stats['count']:.0f}\n"
        result += f"Mean: {stats['mean']:.2f}\n"
        result += f"Median: {stats['50%']:.2f}\n"
        result += f"Min: {stats['min']:.2f}\n"
        result += f"Max: {stats['max']:.2f}\n"
        result += f"Standard Deviation: {stats['std']:.2f}\n"
        
        return result
        
    except Exception as e:
        return f"Error in filter_and_get_statistics: {e}"

def count_records_by_conditions(df, filter_conditions):
    """
    Counts records matching specific conditions.
    
    Args:
        df: DataFrame to analyze
        filter_conditions: Dict of {column_name: value} pairs for filtering
    """
    try:
        # Start with the full dataframe
        filtered_df = df.copy()
        
        # Apply each filter condition
        filter_description = []
        for column, value in filter_conditions.items():
            if column not in df.columns:
                return f"Error: Filter column '{column}' not found in the DataFrame."
            
            filtered_df = filtered_df[filtered_df[column] == value]
            filter_description.append(f"{column} = '{value}'")
        
        conditions_str = " AND ".join(filter_description)
        count = len(filtered_df)
        
        return f"Number of records where {conditions_str}: {count}"
        
    except Exception as e:
        return f"Error in count_records_by_conditions: {e}"
