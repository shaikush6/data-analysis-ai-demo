import os
import json
import base64
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_from_directory
from dotenv import load_dotenv
import yaml

from orchestrator import Orchestrator

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')

# Global orchestrator instance
orchestrator = None

def initialize_orchestrator():
    """Initialize the orchestrator with OpenAI API key and config"""
    global orchestrator

    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key:
        raise ValueError("OPENAI_API_KEY not found in .env file")

    try:
        with open("config.yaml", "r") as f:
            config = yaml.safe_load(f)
    except FileNotFoundError:
        raise FileNotFoundError("config.yaml not found")

    orchestrator = Orchestrator(openai_api_key, config)
    return orchestrator

@app.route('/')
def index():
    """Render the main application page"""
    return render_template('index.html')

@app.route('/api/status', methods=['GET'])
def get_status():
    """Check if the system is initialized and ready"""
    try:
        if orchestrator is None:
            initialize_orchestrator()

        status = {
            'ready': True,
            'data_loaded': not orchestrator.df.empty,
            'data_shape': orchestrator.df.shape if not orchestrator.df.empty else None,
            'columns': orchestrator.df.columns.tolist() if not orchestrator.df.empty else []
        }
        return jsonify(status)
    except Exception as e:
        return jsonify({'ready': False, 'error': str(e)}), 500

@app.route('/api/analyze', methods=['POST'])
def analyze():
    """Process a user's data analysis request"""
    try:
        if orchestrator is None:
            initialize_orchestrator()

        data = request.get_json()
        user_request = data.get('query', '')

        if not user_request:
            return jsonify({'error': 'No query provided'}), 400

        # Capture the analysis result
        result = process_user_request(user_request)

        return jsonify(result)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

def process_user_request(user_request):
    """Process the user request and return structured results"""
    if orchestrator.df.empty:
        return {
            'success': False,
            'error': 'No data loaded. Please ensure the default data file exists.'
        }

    # Prepare the prompt
    prompt_template = orchestrator.config['prompts']['analysis_orchestration']
    data_info = orchestrator._get_dataframe_info()
    llm_prompt = prompt_template.replace("{{user_request}}", user_request).replace("{{data_info}}", data_info)

    messages = [
        {"role": "system", "content": "You are a helpful data analysis assistant. Respond in JSON format as specified."},
        {"role": "user", "content": llm_prompt}
    ]

    try:
        # Get LLM response
        response = orchestrator.client.chat.completions.create(
            model=orchestrator.current_model,
            messages=messages,
            response_format={"type": "json_object"}
        )

        llm_output = response.choices[0].message.content
        parsed_llm_output = json.loads(llm_output)

        action_type = parsed_llm_output.get("action")
        result = {
            'success': True,
            'action': action_type,
            'timestamp': datetime.now().isoformat()
        }

        if action_type == "call_tool":
            tool_name = parsed_llm_output.get("tool_name")
            arguments = parsed_llm_output.get("arguments", {})

            if tool_name in orchestrator.available_tools:
                # Handle df argument
                if 'df' in arguments and arguments['df'] == 'df':
                    arguments['df'] = orchestrator.df

                tool_function = orchestrator.available_tools[tool_name]
                tool_result = tool_function(**arguments)

                result['tool_name'] = tool_name
                result['tool_arguments'] = {k: v for k, v in arguments.items() if k != 'df'}
                result['tool_result'] = str(tool_result)

                # Check if a chart was created
                chart_path = None
                if 'visualizer' in tool_name:
                    # The chart should be in plots/ directory
                    title = arguments.get('title', 'chart')
                    # Clean the title to create filename
                    safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).rstrip()
                    safe_title = safe_title.replace(' ', '_')
                    chart_path = f"{safe_title}.png"

                    result['chart_path'] = chart_path

                # Get AI summary
                summary = get_ai_summary(tool_result, user_request)
                result['summary'] = summary

            else:
                result['success'] = False
                result['error'] = f"Tool '{tool_name}' not recognized"

        elif action_type == "respond":
            result['response'] = parsed_llm_output.get('response')

        return result

    except json.JSONDecodeError:
        return {
            'success': False,
            'error': 'Invalid JSON response from AI'
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def get_ai_summary(tool_result, original_request):
    """Get AI-generated summary of the tool result"""
    messages = [
        {"role": "system", "content": "You are a helpful data analysis assistant, summarizing findings concisely."},
        {"role": "user", "content": f"The original request was: '{original_request}'. The tool produced the following result: {tool_result}. Please provide a concise summary, key insights, and 2-3 actionable items for a business audience based on this result."},
    ]

    try:
        response = orchestrator.client.chat.completions.create(
            model=orchestrator.current_model,
            messages=messages
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Summary generation failed: {str(e)}"

@app.route('/api/plots/<path:filename>')
def serve_plot(filename):
    """Serve generated plot images"""
    plots_dir = orchestrator.config['visualization_settings']['plots_dir']
    return send_from_directory(plots_dir, filename)

@app.route('/api/data-preview', methods=['GET'])
def data_preview():
    """Get a preview of the loaded data"""
    try:
        if orchestrator is None:
            initialize_orchestrator()

        if orchestrator.df.empty:
            return jsonify({'error': 'No data loaded'}), 404

        preview = {
            'columns': orchestrator.df.columns.tolist(),
            'dtypes': orchestrator.df.dtypes.astype(str).to_dict(),
            'shape': orchestrator.df.shape,
            'head': orchestrator.df.head(10).to_dict('records'),
            'summary': {
                'total_records': len(orchestrator.df),
                'numeric_columns': orchestrator.df.select_dtypes(include=['number']).columns.tolist(),
                'categorical_columns': orchestrator.df.select_dtypes(include=['object']).columns.tolist()
            }
        }

        return jsonify(preview)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    try:
        initialize_orchestrator()
        print("AI Data Analysis Web App initialized successfully!")
        print("Data shape:", orchestrator.df.shape)
        print("Columns:", orchestrator.df.columns.tolist())
        print("\nStarting web server at http://localhost:5000")
        app.run(debug=True, host='0.0.0.0', port=5000)
    except Exception as e:
        print(f"Failed to initialize: {e}")
        print("Please ensure:")
        print("1. OPENAI_API_KEY is set in .env file")
        print("2. config.yaml exists")
        print("3. Data file exists in the data/ directory")
