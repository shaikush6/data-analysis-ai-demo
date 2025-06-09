import os
from dotenv import load_dotenv
import yaml

# Local imports
from orchestrator import Orchestrator

def main():
    # Load environment variables from .env file
    load_dotenv()

    # Get OpenAI API Key
    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key:
        print("Error: OPENAI_API_KEY not found in .env file.")
        print("Please create a .env file and add OPENAI_API_KEY=your_key_here")
        return

    # Load configuration
    try:
        with open("config.yaml", "r") as f:
            config = yaml.safe_load(f)
    except FileNotFoundError:
        print("Error: config.yaml not found. Please create it.")
        return

    print("AI Data Analysis Demo Initialized.")
    print("Type 'exit' to quit.")

    # Initialize the Orchestrator
    orchestrator = Orchestrator(openai_api_key, config)

    # Main interaction loop
    while True:
        user_request = input("\nYour data analysis request (e.g., 'Analyze customer satisfaction'):\n> ")
        if user_request.lower() == 'exit':
            break

        # Process the request
        print("\nProcessing request...")
        orchestrator.process_request(user_request)

if __name__ == "__main__":
    main()
