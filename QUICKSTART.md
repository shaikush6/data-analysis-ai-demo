# 🚀 Quick Start Guide - AI Data Analytics Web UI

Get up and running with the beautiful web interface in 3 minutes!

## Prerequisites

- Python 3.8 or higher
- An OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

## Step-by-Step Setup

### 1. Set Up Your API Key

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Then edit `.env` and add your OpenAI API key:

```
OPENAI_API_KEY=sk-your-actual-api-key-here
```

### 2. Launch the Web App

#### On Linux/Mac:
```bash
./start_web.sh
```

#### On Windows:
```batch
start_web.bat
```

#### Or manually:
```bash
# Create virtual environment
python -m venv .venv

# Activate it
source .venv/bin/activate  # Linux/Mac
# OR
.venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Run the app
python app.py
```

### 3. Open Your Browser

Navigate to: **http://localhost:5000**

## Using the Web Interface

### Chat Interface
1. Type your question in natural language in the input box at the bottom
2. Press **Enter** or click **Send**
3. Watch as the AI analyzes your data and provides insights
4. Charts appear automatically when relevant

### Quick Actions (Sidebar)
Click any of the quick action buttons for instant analysis:
- **Dataset Summary** - Get an overview of your data
- **Calculate Average** - Compute averages quickly
- **Find Outliers** - Identify unusual data points
- **Create Chart** - Generate visualizations

### Data Explorer
Click **"View Data"** in the sidebar to:
- See your dataset structure
- Preview sample records
- View column types and statistics

### Example Queries to Try

```
What's the average purchase amount of Male VIP customers?
```

```
Show me statistics for purchase amounts in the Electronics category
```

```
How many Female Premium members are there?
```

```
Create a bar chart showing purchase amounts by product category
```

```
Find outliers in the purchase amount data
```

```
What's the median satisfaction rating by membership type?
```

## Keyboard Shortcuts

- `Ctrl/Cmd + Enter` - Send your query
- `Escape` - Close modal windows

## Features You'll Love

### Visual Design
- 🎨 Modern dark theme with gradient effects
- ✨ Smooth animations and transitions
- 🌟 Animated particle background
- 📊 Charts displayed inline with results

### Smart AI
- 🧠 Understands natural language
- 🔍 Automatically filters data based on your criteria
- 💡 Provides business insights and recommendations
- 📈 Creates appropriate visualizations

### User Experience
- ⚡ Real-time responses
- 💬 Chat-style conversation flow
- 🎯 One-click quick actions
- 📱 Responsive design (works on all devices)

## Troubleshooting

### "System not ready" error
- Check that your `.env` file exists with a valid `OPENAI_API_KEY`
- Ensure `data/data_sample_level_1.csv` exists

### Charts not displaying
- Charts are saved to the `plots/` directory
- The app needs write permissions to create this folder

### Port 5000 already in use
Edit `app.py` and change the port:
```python
app.run(debug=True, host='0.0.0.0', port=8000)  # Use port 8000 instead
```

## What's Next?

- Try different types of questions
- Explore advanced filtering queries
- Request different chart types
- Ask for statistical analysis

## Need Help?

- Check the main [README.md](README.md) for detailed documentation
- Review [config.yaml](config.yaml) for configuration options
- Look at example queries in the sidebar

---

**Enjoy your AI-powered data analysis! 🎉**
