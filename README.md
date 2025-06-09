# 🤖 AI-Powered Data Analysis Demo

An intelligent data analysis tool that uses AI to understand natural language queries and automatically perform complex data analysis tasks.

## ✨ Features

- **Natural Language Processing**: Ask questions in plain English like "What's the average purchase amount of Male VIP customers?"
- **Advanced Filtering**: Automatically filters data based on multiple conditions
- **Smart Visualizations**: Creates charts and graphs based on your requests
- **Comprehensive Analytics**: Statistical analysis, outlier detection, and business insights
- **AI-Generated Insights**: Provides actionable business recommendations

## 🛠️ Available Analysis Tools

### Basic Analytics
- `calculate_average()` - Simple averages of any column
- `find_median_by_group()` - Median values grouped by categories  
- `summarize_dataframe()` - Complete data overview with statistics
- `identify_outliers_iqr()` - Find unusual values in data

### Advanced Filtering
- `filter_and_calculate_average()` - Filtered averages (e.g., "Male VIP customers")
- `filter_and_get_statistics()` - Full statistics on filtered data
- `count_records_by_conditions()` - Count specific subsets

### Visualizations
- `create_bar_chart()` - Bar charts saved as PNG files
- `create_line_chart()` - Line charts saved as PNG files

## 🚀 Quick Start

1. **Clone the repository**
   ```bash
   git clone https://github.com/shaikush6/ai-data-analysis-demo.git
   cd ai-data-analysis-demo
   ```

2. **Set up virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   # Create .env file with your OpenAI API key
   echo "OPENAI_API_KEY=your_key_here" > .env
   ```

5. **Run the demo**
   ```bash
   python main.py
   ```

## 💡 Example Queries

- "What's the average purchase amount of Male VIP customers?"
- "Show me statistics for purchase amounts in the Electronics category"
- "How many Female Premium members are there?"
- "Create a bar chart showing purchase amounts by product category"
- "Find outliers in the purchase amount data"

## 📊 Sample Data

The demo includes sample customer data with:
- Customer demographics (age, gender)
- Membership types (Basic, Premium, VIP)
- Purchase amounts and product categories
- Satisfaction ratings
- Survey responses

## 🔧 Configuration

The system is configurable via `config.yaml`:
- AI model selection (GPT-4, GPT-3.5-turbo)
- Data source configuration
- Visualization settings
- Custom prompts

## 📁 Project Structure

```
data_analysis_ai_demo/
├── main.py              # Main application entry point
├── orchestrator.py      # AI orchestration logic
├── data_tools.py        # Data analysis functions
├── data_loader.py       # Data loading utilities
├── visualizer.py        # Chart generation
├── config.yaml          # Configuration settings
├── requirements.txt     # Python dependencies
├── data/                # Sample data files
├── plots/              # Generated visualizations
└── .venv/              # Virtual environment
```

## 🤝 Contributing

This project demonstrates AI-powered data analysis capabilities. Feel free to:
- Add new analysis functions
- Improve visualization options
- Enhance AI prompts
- Add support for different data formats

## 📝 License

MIT License - feel free to use this as a starting point for your own AI-powered analytics tools!

## 👨‍💻 Author

**Shai Kush** - [GitHub](https://github.com/shaikush6)

*Building the future with AI, one project at a time* 🚀