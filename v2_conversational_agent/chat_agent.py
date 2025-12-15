"""
V2: Interactive Support Chat Agent
Real-time conversational AI assistant with context persistence.
"""

import os
import sys
from typing import List, Dict, Any
from openai import OpenAI
from dotenv import load_dotenv
from agent_core import process_conversation


# Load environment variables
load_dotenv()

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def load_system_prompt() -> str:
    """Load the conversational system prompt."""
    with open("system_prompt.txt", "r", encoding="utf-8") as f:
        return f.read()


class SupportChatSession:
    """Manages an interactive support chat session with conversation memory."""
    
    def __init__(self, customer_id: str = None, plan: str = "Free", region: str = "Global"):
        """
        Initialize a chat session.
        
        Args:
            customer_id: Customer identifier (defaults to demo user)
            plan: Customer plan tier (Free, Pro, Enterprise)
            region: Customer region (Global, USA, Europe, Asia, etc.)
        """
        self.customer_id = customer_id or "demo_user_001"
        self.plan = plan
        self.region = region
        self.conversation_history: List[Dict[str, str]] = []
        self.system_prompt = load_system_prompt()
        self.turn_count = 0
        
    def get_customer_metadata(self) -> Dict[str, Any]:
        """Get current customer metadata."""
        return {
            "customer_id": self.customer_id,
            "plan": self.plan,
            "region": self.region,
            "turn_count": self.turn_count
        }
    
    def add_user_message(self, message: str):
        """Add user message to conversation history."""
        self.conversation_history.append({
            "role": "user",
            "content": message
        })
        self.turn_count += 1
    
    def add_assistant_message(self, message: str):
        """Add assistant message to conversation history."""
        self.conversation_history.append({
            "role": "assistant",
            "content": message
        })
    
    def get_response(self, user_message: str, verbose: bool = False) -> str:
        """
        Get assistant response to user message.
        
        Args:
            user_message: User's message
            verbose: Whether to show detailed processing info
            
        Returns:
            Assistant's response text
        """
        # Add user message to history
        self.add_user_message(user_message)
        
        # Process conversation
        result = process_conversation(
            conversation_history=self.conversation_history,
            customer_metadata=self.get_customer_metadata(),
            system_prompt=self.system_prompt,
            client=client,
            verbose=verbose
        )
        
        # Extract response
        response = result.get("response", "I apologize, but I'm having trouble processing your request right now.")
        
        # Add assistant response to history
        self.add_assistant_message(response)
        
        return response
    
    def clear_history(self):
        """Clear conversation history (start fresh)."""
        self.conversation_history = []
        self.turn_count = 0


def print_welcome():
    """Print welcome message."""
    print("\n" + "="*70)
    print("  V2: INTERACTIVE SUPPORT CHAT ASSISTANT")
    print("="*70)
    print("\nWelcome! I'm your AI support assistant.")
    print("I can help you with:")
    print("  • Technical issues and errors")
    print("  • Billing and account questions")
    print("  • Feature requests and product questions")
    print("  • General support inquiries")
    print("\nI have access to:")
    print("  ✓ Knowledge base with solutions")
    print("  ✓ Customer account information")
    print("  ✓ Real-time system status")
    print("\nCommands:")
    print("  • Type your message to chat")
    print("  • 'exit' or 'quit' - End conversation")
    print("  • 'clear' - Start new conversation")
    print("  • 'help' - Show commands")
    print("  • 'status' - Show session info")
    print("="*70 + "\n")


def print_help():
    """Print help information."""
    print("\n" + "-"*70)
    print("AVAILABLE COMMANDS:")
    print("-"*70)
    print("  exit, quit       - End the chat session")
    print("  clear            - Clear conversation history and start fresh")
    print("  help             - Show this help message")
    print("  status           - Show current session info")
    print("-"*70 + "\n")


def print_status(session: SupportChatSession):
    """Print current session status."""
    print("\n" + "-"*70)
    print("SESSION STATUS:")
    print("-"*70)
    print(f"  Customer ID:  {session.customer_id}")
    print(f"  Plan:         {session.plan}")
    print(f"  Region:       {session.region}")
    print(f"  Messages:     {len(session.conversation_history)}")
    print(f"  Turns:        {session.turn_count}")
    print("-"*70 + "\n")


def setup_session() -> SupportChatSession:
    """Set up chat session with optional customer details."""
    print("\nSession Setup (press Enter to use defaults)")
    print("-" * 70)
    
    customer_id = input("Customer ID [demo_user_001]: ").strip()
    if not customer_id:
        customer_id = "demo_user_001"
    
    plan = input("Plan (Free/Pro/Enterprise) [Free]: ").strip()
    if not plan:
        plan = "Free"
    elif plan.lower() not in ["free", "pro", "enterprise"]:
        print(f"Invalid plan '{plan}', using 'Free'")
        plan = "Free"
    else:
        plan = plan.capitalize()
    
    region = input("Region (Global/USA/Europe/Asia) [Global]: ").strip()
    if not region:
        region = "Global"
    
    print(f"\n✓ Session created for {customer_id} ({plan} plan, {region} region)")
    
    return SupportChatSession(customer_id=customer_id, plan=plan, region=region)


def run_interactive_chat(verbose: bool = False):
    """
    Run the interactive chat interface.
    
    Args:
        verbose: Whether to show detailed processing information
    """
    print_welcome()
    
    # Set up session
    session = setup_session()
    
    print("\nYou can start chatting now!\n")
    
    # Main conversation loop
    while True:
        try:
            # Get user input
            user_input = input("You: ").strip()
            
            # Handle empty input
            if not user_input:
                continue
            
            # Handle commands
            if user_input.lower() in ['exit', 'quit']:
                print("\nThank you for using the Support Chat Assistant. Goodbye! 👋\n")
                break
            
            elif user_input.lower() == 'clear':
                session.clear_history()
                print("\n✓ Conversation history cleared. Starting fresh!\n")
                continue
            
            elif user_input.lower() == 'help':
                print_help()
                continue
            
            elif user_input.lower() == 'status':
                print_status(session)
                continue
            
            # Get assistant response
            print("\nAssistant: ", end="", flush=True)
            
            if verbose:
                print()  # New line for verbose output
            
            response = session.get_response(user_input, verbose=verbose)
            
            if not verbose:
                print(response)
            else:
                print(f"\n{response}")
            
            print()  # Empty line for readability
            
        except KeyboardInterrupt:
            print("\n\nSession interrupted. Goodbye! 👋\n")
            break
        
        except Exception as e:
            print(f"\n❌ Error: {e}")
            print("Please try again or type 'exit' to quit.\n")


def main():
    """Main entry point."""
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("\n❌ ERROR: OPENAI_API_KEY environment variable not set")
        print("Please set it in your .env file or environment:")
        print("  export OPENAI_API_KEY='your-api-key'  # Linux/Mac")
        print("  $env:OPENAI_API_KEY='your-api-key'    # Windows PowerShell")
        return
    
    # Check for verbose flag
    verbose = "--verbose" in sys.argv or "-v" in sys.argv
    
    # Run interactive chat
    run_interactive_chat(verbose=verbose)


if __name__ == "__main__":
    main()
