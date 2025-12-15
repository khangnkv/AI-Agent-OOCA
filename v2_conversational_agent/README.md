# V2: Interactive Conversational Support Agent

## Overview

This is the **interactive conversational version** of the Support Ticket Triage Agent. It provides a terminal-based chat interface where customers can have natural conversations with an AI support assistant.

## Purpose

- Customer-facing real-time support
- Natural language interaction
- Continuous conversation context
- Proactive triage and escalation
- Empathetic assistance

## How It Works

1. User launches interactive chat session
2. Configures customer profile (ID, plan, region)
3. Types messages naturally
4. Agent maintains conversation history
5. Agent proactively uses tools to help:
   - `check_customer_history()` - Account details
   - `search_knowledge_base()` - KB articles
   - `check_system_status()` - System health
6. Agent responds conversationally with empathy
7. Agent continuously assesses urgency
8. Agent escalates when needed

## Architecture

### agent_core.py
Reusable conversation processing engine:
- `process_conversation()` - Core function-calling loop
- Maintains conversation history
- Executes tools transparently
- Returns natural language responses

### chat_agent.py
Interactive terminal interface:
- `SupportChatSession` class - Session management
- Interactive loop with user input
- Commands: exit, clear, help, status
- Verbose mode for debugging

## Usage

### Prerequisites

```bash
# Set OpenAI API key
export OPENAI_API_KEY='your-api-key-here'  # Linux/Mac
$env:OPENAI_API_KEY='your-api-key-here'    # Windows
```

### Basic Usage

```bash
cd v2_conversational_agent
python chat_agent.py
```

### Verbose Mode

See tool calls and internal processing:

```bash
python chat_agent.py --verbose
```

or

```bash
python chat_agent.py -v
```

## Example Session

```
====================================================================================================
🤖 AI Support Assistant - Interactive Session
====================================================================================================

This is V2: Interactive Conversational Support Agent

Features:
  • Natural language conversation
  • Conversation memory (full context)
  • Automatic KB search and customer lookup
  • Continuous urgency assessment
  • Proactive escalation

Commands:
  Type 'exit' or 'quit' to end session
  Type 'clear' to reset conversation
  Type 'help' to see this message
  Type 'status' to view session info

====================================================================================================

Let's set up your session...

Enter customer ID (e.g., cust_pro_001): cust_enterprise_001
Enter plan (free/pro/enterprise): enterprise
Enter region (global/us-east/eu-west/asia-pacific): asia-pacific

✓ Session configured
  Customer: cust_enterprise_001
  Plan: Enterprise
  Region: asia-pacific

Start chatting! The agent will help with your support needs.

====================================================================================================

You: My platform is returning 500 errors, our client demo starts in 1 hour!

[Iteration 1] Calling OpenAI API...
[Tools] Model requested 2 tool call(s)
  → check_customer_history({'customer_id': 'cust_enterprise_001'})
  → check_system_status({'region': 'asia-pacific'})

Agent: I'm escalating this to our infrastructure team immediately. I can see you're on our Enterprise plan 
with 50 seats, and our systems show degraded performance in the Asia-Pacific region right now. Given your 
client demo in 1 hour, this is critical.

I've found our KB article on 500 errors (kb-003) which has immediate troubleshooting steps. While our team 
investigates, can you try:
1. Check if the errors are consistent across all endpoints
2. Clear your cache and retry

Our infrastructure team is being notified now. They'll reach out within 15 minutes. Is there anything 
specific about the errors you're seeing?

You: It's happening on the /api/data endpoint specifically

Agent: Thank you for that detail. The /api/data endpoint issue in Asia-Pacific during a client demo is 
exactly the kind of critical context our infrastructure team needs. I'm noting that in the escalation.

Since this is endpoint-specific, it might be a regional routing issue rather than a full platform outage. 
Have you tried accessing from a different region or VPN?

You: exit

[Session Summary]
  Customer: cust_enterprise_001
  Plan: Enterprise
  Region: asia-pacific
  Turns: 2
  Total Messages: 5 (2 user, 2 assistant, 1 system)

Goodbye! 👋
====================================================================================================
```

## Commands

### During Chat

- **exit** or **quit** - End the session
- **clear** - Reset conversation history (start fresh)
- **help** - Show available commands
- **status** - View current session info

### Session Status Output

```
====================================================================================================
📊 Session Status
====================================================================================================

Customer: cust_enterprise_001
Plan: Enterprise
Region: asia-pacific

Conversation:
  Turns: 2
  Messages: 5
  - System messages: 1
  - User messages: 2
  - Assistant messages: 2

====================================================================================================
```

## Features

### Conversation Memory
- Full conversation history maintained in memory
- Context from previous messages informs responses
- Session tracking (customer_id, plan, region, turn count)

### Natural Language
- Conversational tone with empathy
- No JSON output (human-friendly responses)
- Proactive communication style

### Continuous Triage
- Urgency assessed across all turns
- Automatic escalation when:
  - Enterprise customer has critical issue
  - Security-related concerns mentioned
  - User expresses frustration/anger
  - Deadline approaching (e.g., "in 1 hour")
  
### Tool Usage
Agent automatically uses tools without exposing mechanics:
- Checks customer history to personalize response
- Searches KB for relevant articles
- Checks system status to diagnose issues
- All transparent to user (unless verbose mode)

## Files

- `chat_agent.py` - Interactive terminal interface
- `agent_core.py` - Core conversation processing engine
- `tools.py` - Tool implementations
- `system_prompt.txt` - Conversational system prompt
- `knowledge_base.json` - Mock KB articles
- `README.md` - This file

## System Prompt Characteristics

The conversational system prompt emphasizes:

✅ **Empathy** - Acknowledge frustration, show understanding  
✅ **Natural Language** - Conversational responses, not JSON  
✅ **Proactive** - Use tools automatically to help  
✅ **Continuous Triage** - Assess urgency across full conversation  
✅ **Escalation** - Know when to escalate to humans  

## Comparison to V1

| Feature | V1 Batch | V2 Conversational |
|---------|----------|-------------------|
| Interface | One-shot batch | Interactive chat |
| Input | JSON file | User typing |
| Output | Structured JSON | Natural language |
| Context | Single ticket | Full conversation |
| Memory | None | Full history |
| Tone | Analytical | Empathetic |
| Escalation | Post-analysis | Real-time |
| Use Case | Bulk processing | Customer support |

## When to Use V2

- Real-time customer support
- Live chat assistance
- Building conversational AI
- Multi-turn problem solving
- Escalation with context
- Customer-facing applications

## Implementation Details

### SupportChatSession Class

```python
class SupportChatSession:
    def __init__(self, customer_id, plan, region):
        self.customer_id = customer_id
        self.plan = plan
        self.region = region
        self.conversation_history = []
        self.turn_count = 0
    
    def get_response(self, user_message, verbose=False):
        # Add user message to history
        # Process conversation through agent_core
        # Return natural language response
    
    def clear_history(self):
        # Reset conversation, keep customer metadata
```

### Process Flow

1. User types message
2. Message added to conversation_history[]
3. agent_core.process_conversation() called with:
   - conversation_history
   - customer_metadata
   - system_prompt
   - OpenAI client
   - verbose flag
4. Function-calling loop executes tools
5. Natural language response returned
6. Response added to conversation_history[]
7. Loop continues until user exits

## Verbose Mode Details

When running with `--verbose` or `-v`, you'll see:

```
[Iteration 1] Calling OpenAI API...
[Tools] Model requested 2 tool call(s)
  → Calling check_customer_history with args: {'customer_id': 'cust_enterprise_001'}
  ← Result: {'customer_id': 'cust_enterprise_001', 'plan': 'Enterprise', ...}
  → Calling search_knowledge_base with args: {'query': '500 errors'}
  ← Result: [{'id': 'kb-003', 'title': 'Resolving 500 Internal Server Errors', ...}]
[Iteration 2] Calling OpenAI API...
[Final Response] Model completed response after 2 iterations
[Tools Called] Total: 2
```

This is helpful for:
- Debugging tool calls
- Understanding agent reasoning
- Verifying KB searches
- Testing tool integration

## Code Architecture

```
chat_agent.py (260 lines)
├── SupportChatSession class
│   ├── get_response() - Main interaction
│   ├── add_user_message()
│   ├── add_assistant_message()
│   ├── clear_history()
│   └── get_customer_metadata()
├── run_interactive_chat() - Main loop
├── setup_session() - Configure customer
├── print_welcome() - UI
├── print_help() - Commands
└── print_status() - Session info

agent_core.py (130 lines)
├── execute_tool_call() - Tool execution wrapper
└── process_conversation() - Core engine
    ├── Input: conversation_history, customer_metadata
    ├── Process: Function-calling loop
    └── Output: {response, tool_calls, iterations}
```

---

**Status**: ✅ New implementation  
**Mode**: Interactive conversational  
**Output**: Natural language
