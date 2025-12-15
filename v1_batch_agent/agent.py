"""
V1: Support Ticket Triage Agent (Batch Mode)
Original one-time batch processing implementation.
Processes tickets from sample_tickets.json and generates structured JSON output.
"""

import os
import json
from typing import Dict, Any, List
from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOL_DEFINITIONS, TOOL_FUNCTIONS


# Load environment variables
load_dotenv()

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def load_system_prompt() -> str:
    """Load the system prompt from file."""
    with open("system_prompt.txt", "r", encoding="utf-8") as f:
        return f.read()


def load_sample_tickets() -> List[Dict[str, Any]]:
    """Load sample tickets from JSON file."""
    with open("sample_tickets.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    return data["tickets"]


def execute_tool_call(tool_name: str, tool_args: Dict[str, Any]) -> Any:
    """
    Execute a tool function call.
    
    Args:
        tool_name: Name of the tool to execute
        tool_args: Arguments to pass to the tool
        
    Returns:
        Tool execution result
    """
    if tool_name not in TOOL_FUNCTIONS:
        return {"error": f"Unknown tool: {tool_name}"}
    
    tool_function = TOOL_FUNCTIONS[tool_name]
    
    try:
        result = tool_function(**tool_args)
        return result
    except Exception as e:
        return {"error": str(e)}


def triage_ticket(ticket: Dict[str, Any], verbose: bool = True) -> Dict[str, Any]:
    """
    Triage a support ticket using OpenAI's function-calling API.
    
    Args:
        ticket: Ticket dict with ticket_id, customer_id, plan, messages, region
        verbose: Whether to print progress information
        
    Returns:
        Triage analysis dict with urgency, team, action, etc.
    """
    system_prompt = load_system_prompt()
    ticket_id = ticket.get("ticket_id", "unknown")
    
    if verbose:
        print(f"\n{'='*70}")
        print(f"Processing Ticket: {ticket_id}")
        print(f"{'='*70}")
        print(f"Customer: {ticket.get('customer_id')}")
        print(f"Plan: {ticket.get('plan')}")
        print(f"Region: {ticket.get('region')}")
        print(f"Messages: {len(ticket.get('messages', []))}")
    
    # Build conversation thread from messages
    messages_list = ticket.get('messages', [])
    conversation_thread = "\n\n".join([
        f"[{msg.get('when')}] {msg.get('text')}"
        for msg in messages_list
    ])
    
    # Build user message with ticket details
    user_message = f"""Analyze this support ticket:

Ticket ID: {ticket.get('ticket_id')}
Customer ID: {ticket.get('customer_id')}
Customer Plan: {ticket.get('plan', 'Unknown')}
Account Age: {ticket.get('months', 'Unknown')} months
Region: {ticket.get('region')}

Conversation Thread:
{conversation_thread}

Use the available tools to gather context, then provide your triage analysis."""

    # Initialize conversation messages
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message}
    ]
    
    tool_call_count = 0
    max_iterations = 10  # Prevent infinite loops
    
    # Function-calling loop
    for iteration in range(max_iterations):
        if verbose:
            print(f"\n[Iteration {iteration + 1}] Calling OpenAI API...")
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=TOOL_DEFINITIONS,
            tool_choice="auto"
        )
        
        response_message = response.choices[0].message
        
        # Check if model wants to call tools
        if response_message.tool_calls:
            if verbose:
                print(f"[Tools] Model requested {len(response_message.tool_calls)} tool call(s)")
            
            # Add assistant's message to conversation
            messages.append(response_message)
            
            # Execute each tool call
            for tool_call in response_message.tool_calls:
                tool_name = tool_call.function.name
                tool_args = json.loads(tool_call.function.arguments)
                
                if verbose:
                    print(f"  → Calling {tool_name} with args: {tool_args}")
                
                # Execute tool
                tool_result = execute_tool_call(tool_name, tool_args)
                tool_call_count += 1
                
                if verbose:
                    print(f"  ← Result: {json.dumps(tool_result, indent=4)}")
                
                # Add tool result to conversation
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": tool_name,
                    "content": json.dumps(tool_result)
                })
        else:
            # No more tool calls - get final response
            final_content = response_message.content
            
            if verbose:
                print(f"\n[Final Response] Model completed analysis")
                print(f"[Tools Called] Total: {tool_call_count}")
            
            # Parse JSON from response
            try:
                # Extract JSON from response (may have markdown code blocks)
                if "```json" in final_content:
                    json_start = final_content.find("```json") + 7
                    json_end = final_content.find("```", json_start)
                    json_str = final_content[json_start:json_end].strip()
                elif "```" in final_content:
                    json_start = final_content.find("```") + 3
                    json_end = final_content.find("```", json_start)
                    json_str = final_content[json_start:json_end].strip()
                else:
                    json_str = final_content.strip()
                
                triage_result = json.loads(json_str)
                
                # Add metadata
                triage_result["_metadata"] = {
                    "tool_calls": tool_call_count,
                    "iterations": iteration + 1
                }
                
                return triage_result
                
            except json.JSONDecodeError as e:
                if verbose:
                    print(f"\n[Error] Failed to parse JSON from response: {e}")
                    print(f"Raw response: {final_content}")
                
                return {
                    "error": "Failed to parse JSON from model response",
                    "raw_response": final_content,
                    "ticket_id": ticket_id
                }
    
    # Max iterations reached
    return {
        "error": "Max iterations reached without final response",
        "ticket_id": ticket_id
    }


def process_all_tickets(verbose: bool = True) -> List[Dict[str, Any]]:
    """
    Process all sample tickets.
    
    Args:
        verbose: Whether to print progress information
        
    Returns:
        List of triage results
    """
    tickets = load_sample_tickets()
    results = []
    
    print(f"\n{'#'*70}")
    print(f"# V1: Batch Ticket Triage Agent")
    print(f"# Processing {len(tickets)} tickets")
    print(f"{'#'*70}")
    
    for ticket in tickets:
        result = triage_ticket(ticket, verbose=verbose)
        results.append(result)
        
        if verbose and "error" not in result:
            print(f"\n[Result Summary]")
            print(f"  Urgency: {result.get('urgency')}")
            print(f"  Team: {result.get('recommended_team')}")
            print(f"  Action: {result.get('recommended_action')}")
            print(f"  Sentiment: {result.get('sentiment')}")
            print(f"  Issue Type: {result.get('issue_type')}")
    
    return results


def save_results(results: List[Dict[str, Any]], output_file: str = "triage_results.json"):
    """Save triage results to JSON file."""
    with open(output_file, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\n[Saved] Results written to {output_file}")


def main():
    """Main entry point."""
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("\n❌ ERROR: OPENAI_API_KEY environment variable not set")
        print("Please set it in your .env file or environment:")
        print("  export OPENAI_API_KEY='your-api-key'  # Linux/Mac")
        print("  $env:OPENAI_API_KEY='your-api-key'    # Windows PowerShell")
        return
    
    # Process all tickets
    results = process_all_tickets(verbose=True)
    
    # Save results
    save_results(results)
    
    # Print final summary
    print(f"\n{'#'*70}")
    print(f"# Processing Complete")
    print(f"{'#'*70}")
    print(f"Total tickets processed: {len(results)}")
    
    success_count = sum(1 for r in results if "error" not in r)
    print(f"Successful: {success_count}")
    
    if success_count < len(results):
        error_count = len(results) - success_count
        print(f"Failed: {error_count}")


if __name__ == "__main__":
    main()
