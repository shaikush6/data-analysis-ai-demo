import os
import json
import pandas as pd
from openai import OpenAI

# Import our custom tools and data loader
import data_tools
import visualizer
import data_loader

class Orchestrator:
    def __init__(self, openai_api_key, config):
        self.client = OpenAI(api_key=openai_api_key)
        self.config = config
        self.df = None # This will hold our DataFrame
        self.current_model = self.config['openai']['default_model']
        self.data_dir = self.config['data']['data_dir']

        # Available tools that the LLM can call (mapped to actual functions)
        self.available_tools = {
            "data_tools.calculate_average": data_tools.calculate_average,
            "data_tools.find_median_by_group": data_tools.find_median_by_group,
            "visualizer.create_bar_chart": visualizer.create_bar_chart,
            "visualizer.create_line_chart": visualizer.create_line_chart,
            "data_tools.summarize_dataframe": data_tools.summarize_dataframe,
            "data_tools.identify_outliers_iqr": data_tools.identify_outliers_iqr,
            "data_tools.filter_and_calculate_average": data_tools.filter_and_calculate_average,
            "data_tools.filter_and_get_statistics": data_tools.filter_and_get_statistics,
            "data_tools.count_records_by_conditions": data_tools.count_records_by_conditions
        }

        # Load default data when orchestrator is initialized
        self._load_default_data()

    def _load_default_data(self):
        default_file = self.config['data']['default_data_file']
        file_path = os.path.join(self.data_dir, default_file)
        try:
            # Determine loader based on file extension
            if default_file.endswith('.csv'):
                self.df = data_loader.load_csv(file_path)
            elif default_file.endswith('.json'):
                self.df = data_loader.load_json(file_path)
            else:
                print(f"Warning: Unsupported default data file type for '{default_file}'.")
                self.df = pd.DataFrame()
                return

            print(f"Loaded default data from: {file_path}")
            print(f"Data shape: {self.df.shape}")
        except FileNotFoundError:
            print(f"Warning: Default data file '{file_path}' not found. Please ensure it exists in the '{self.data_dir}' directory.")
            self.df = pd.DataFrame() # Initialize empty DataFrame
        except Exception as e:
            print(f"Error loading default data: {e}")
            self.df = pd.DataFrame()

    def _get_dataframe_info(self):
        "Generates a string summary of the current DataFrame"
        if self.df.empty:
            return "No data loaded."

        info = f"Columns: {', '.join(self.df.columns.tolist())}\n"
        info += f"Shape: {self.df.shape}\n"
        info += f"First 5 rows:\n{self.df.head().to_string()}\n"
        info += f"Data types:\n{self.df.dtypes.to_string()}\n"
        return info

    def process_request(self, user_request):
        if self.df.empty:
            print("Please load data first. Default data was not found or failed to load.")
            return

        # Prepare the prompt for the LLM based on config
        prompt_template = self.config['prompts']['analysis_orchestration']
        data_info = self._get_dataframe_info()
        llm_prompt = prompt_template.replace("{{user_request}}", user_request).replace("{{data_info}}", data_info)

        messages = [
            {"role": "system", "content": "You are a helpful data analysis assistant. Respond in JSON format as specified."},
            {"role": "user", "content": llm_prompt}
        ]

        try:
            response = self.client.chat.completions.create(
                model=self.current_model,
                messages=messages,
                response_format={"type": "json_object"} # Force JSON output
            )

            llm_output = response.choices[0].message.content
            print(f"LLM Raw Output:\n{llm_output}")

            parsed_llm_output = json.loads(llm_output)

            action_type = parsed_llm_output.get("action")

            if action_type == "call_tool":
                tool_name = parsed_llm_output.get("tool_name")
                arguments = parsed_llm_output.get("arguments", {})

                if tool_name in self.available_tools:
                    print(f"Calling tool: {tool_name} with arguments: {arguments}")
                    # Special handling for 'df' argument - ensure it's the actual DataFrame
                    if 'df' in arguments and arguments['df'] == 'df':
                        arguments['df'] = self.df

                    tool_function = self.available_tools[tool_name]
                    tool_result = tool_function(**arguments)

                    print(f"Tool Result: {tool_result}")

                    # Now, ask LLM to summarize the tool result
                    self._summarize_tool_result(tool_result, user_request)

                else:
                    print(f"Error: Tool '{tool_name}' not recognized or available.")
                    self. _summarize_tool_result(f"Error: Tool '{tool_name}' not recognized or available.", user_request)

            elif action_type == "respond":
                print(f"AI Response: {parsed_llm_output.get('response')}")

            else:
                print("LLM did not provide a recognized action type (call_tool or respond).")
                print(f"Raw LLM response: {llm_output}")

        except json.JSONDecodeError:
            print("Error: LLM response was not valid JSON.")
            print(f"Raw LLM response: {llm_output}")
        except Exception as e:
            print(f"An error occurred during LLM interaction or processing: {e}")

    def _summarize_tool_result(self, tool_result, original_request):
        "Asks the LLM to summarize the output of a tool."
        prompt_template = self.config['prompts']['summarize_results']
        llm_prompt = prompt_template.replace("{{results_text}}", str(tool_result))

        messages = [
            {"role": "system", "content": "You are a helpful data analysis assistant, summarizing findings concisely."},
            {"role": "user", "content": f"The original request was: '{original_request}'. The tool produced the following result: {tool_result}. Please provide a concise summary, key insights, and 2-3 actionable items for a business audience based on this result."},
        ]

        try:
            response = self.client.chat.completions.create(
                model=self.current_model,
                messages=messages
            )
            print("\n--- AI Insight Summary & Action Items ---")
            print(response.choices[0].message.content)
            print("---------------------------------------")
        except Exception as e:
            print(f"Error summarizing tool result: {e}")
            print(f"Tool Result: {tool_result}")
