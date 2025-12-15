"""
V2: Conversational Agent Core Logic
Reusable conversation processing engine for interactive support assistant.
"""

import json
from typing import Dict, Any, List
from openai import OpenAI
import os
from tools import TOOL_DEFINITIONS, TOOL_FUNCTIONS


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


def process_conversation(
    conversation_history: List[Dict[str, str]],
    customer_metadata: Dict[str, Any],
    system_prompt: str,
    client: OpenAI,
    verbose: bool = False
) -> Dict[str, Any]:
    """
    Core conversation processing logic with OpenAI function-calling.
    
    This function powers the conversational assistant by:
    1. Maintaining conversation context
    2. Calling tools to gather information
    3. Generating natural language responses
    
    Args:
        conversation_history: List of message dicts with role and content
        customer_metadata: Customer info (customer_id, plan, region, etc.)
        system_prompt: System instructions for the agent
        client: OpenAI client instance
        verbose: Whether to print progress information
        
    Returns:
        Dict containing:
            - response: Natural language response
            - tool_calls: Number of tools called
            - iterations: Number of API iterations
            - customer_metadata: Customer information used
    """
    # Initialize conversation with system prompt
    messages = [{"role": "system", "content": system_prompt}] + conversation_history
    
    tool_call_count = 0
    max_iterations = 10
    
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
                print(f"\n[Final Response] Model completed")
                print(f"[Tools Called] Total: {tool_call_count}")
            
            return {
                "response": final_content,
                "tool_calls": tool_call_count,
                "iterations": iteration + 1,
                "customer_metadata": customer_metadata
            }
    
    # Max iterations reached
    return {
        "response": "I apologize, but I'm having trouble processing your request right now. Please try again.",
        "tool_calls": tool_call_count,
        "iterations": max_iterations,
        "error": "Max iterations reached",
        "customer_metadata": customer_metadata
    }
