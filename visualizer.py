import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import yaml

# Load visualization settings from config.yaml
# This block should be carefully placed to ensure config.yaml is loaded
# when visualizer.py is imported.
PLOTS_DIR = "plots/"
DEFAULT_FIGSIZE = [10, 6]
DEFAULT_DPI = 100
DEFAULT_COLORS = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd"] # Matplotlib default colors

try:
    # Get the directory of the current script (visualizer.py)
    script_dir = os.path.dirname(__file__)
    config_path = os.path.join(script_dir, "config.yaml") # config.yaml is in the parent directory

    # Go up one level from script_dir to find config.yaml at project root
    project_root_dir = os.path.abspath(os.path.join(script_dir, os.pardir))
    config_path_at_root = os.path.join(project_root_dir, "config.yaml")

    if os.path.exists(config_path_at_root):
        with open(config_path_at_root, "r") as f:
            config = yaml.safe_load(f)
        vis_settings = config.get('visualization_settings', {})
        PLOTS_DIR = vis_settings.get('plots_dir', PLOTS_DIR)
        DEFAULT_FIGSIZE = vis_settings.get('default_figsize', DEFAULT_FIGSIZE)
        DEFAULT_DPI = vis_settings.get('default_dpi', DEFAULT_DPI)
        DEFAULT_COLORS = vis_settings.get('default_colors', DEFAULT_COLORS)
    else:
        print(f"Warning: config.yaml not found at {config_path_at_root}. Using default visualization settings.")
except Exception as e:
    print(f"Error loading visualization settings from config.yaml: {e}. Using default settings.")


# Ensure a directory for plots exists
os.makedirs(PLOTS_DIR, exist_ok=True)

def create_bar_chart(df, x_column, y_column, title="Bar Chart", save_path=None):
    """Creates and saves a bar chart."""
    if x_column not in df.columns or y_column not in df.columns:
        return f"Error: One or both columns ('{x_column}', '{y_column}') not found for bar chart."

    try:
        plt.figure(figsize=DEFAULT_FIGSIZE, dpi=DEFAULT_DPI)
        sns.barplot(x=df[x_column], y=df[y_column], palette=DEFAULT_COLORS)
        plt.title(title)
        plt.xlabel(x_column)
        plt.ylabel(y_column)
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()

        if save_path is None:
            save_path = os.path.join(PLOTS_DIR, f"{title.replace(' ', '_').lower()}_bar_chart.png")

        plt.savefig(save_path)
        plt.close()
        return f"Bar chart saved to: {save_path}"
    except Exception as e:
        return f"Error creating bar chart: {e}"

def create_line_chart(df, x_column, y_column, title="Line Chart", save_path=None):
    """Creates and saves a line chart."""
    if x_column not in df.columns or y_column not in df.columns:
        return f"Error: One or both columns ('{x_column}', '{y_column}') not found for line chart."

    try:
        plt.figure(figsize=DEFAULT_FIGSIZE, dpi=DEFAULT_DPI)
        sns.lineplot(x=df[x_column], y=df[y_column], palette=DEFAULT_COLORS)
        plt.title(title)
        plt.xlabel(x_column)
        plt.ylabel(y_column)
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()

        if save_path is None:
            save_path = os.path.join(PLOTS_DIR, f"{title.replace(' ', '_').lower()}_line_chart.png")

        plt.savefig(save_path)
        plt.close()
        return f"Line chart saved to: {save_path}"
    except Exception as e:
        return f"Error creating line chart: {e}"

# You can add more chart types here (e.g., scatter_plot, histogram, box_plot)
