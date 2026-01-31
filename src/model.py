import ollama
from typing import Dict, Any, List

class BudgetAdvisor:
    def __init__(self, model_name: str = "mistral"):
        """
        Initialize the BudgetAdvisor with a local Mistral model.
        
        Args:
            model_name: Name of the model in Ollama (default: "mistral")
        """
        self.model_name = model_name
        
    def check_connection(self) -> bool:
        """Check if the model is accessible."""
        try:
            # Simple list command to check connection
            _ = ollama.list()
            return True
        except Exception as e:
            print(f"Connection error: {e}")
            return False
            
    def analyze_spending(self, spending_summary: str) -> str:
        """
        Generate budget advice based on spending summary.
        
        Args:
            spending_summary: Text description of spending.
            
        Returns:
            str: Model's analysis and advice.
        """
        prompt = f"""
        You are an expert financial advisor. Analyze the following monthly spending summary.
        
        Spending Summary:
        {spending_summary}
        """
        
        try:
            response = ollama.chat(model=self.model_name, messages=[
                {
                    'role': 'user',
                    'content': prompt,
                },
            ])
            return response['message']['content']
        except Exception as e:
            return f"Error generating analysis: {e}"

if __name__ == "__main__":
    # Test connection
    advisor = BudgetAdvisor()
    if advisor.check_connection():
        print("Successfully connected to Ollama!")
    else:
        print("Could not connect to Ollama. Make sure it is running.")
