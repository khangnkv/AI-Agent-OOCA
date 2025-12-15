# AI Support Ticket Triage Agent

## Two-Version Repository Structure

This repository demonstrates **two distinct implementations** of an AI-powered support ticket triage system:

1. **V1: Batch Processing Agent** ([v1_batch_agent/](v1_batch_agent/))  
   Original one-shot batch processing implementation for baseline comparison

2. **V2: Interactive Conversational Agent** ([v2_conversational_agent/](v2_conversational_agent/))  
   New interactive chat-based assistant with conversation memory

Both versions use OpenAI's GPT-4 with function-calling to intelligently triage support tickets, but serve different use cases and interfaces.

---

## Quick Start

### Prerequisites

```bash
# Install dependencies
pip install -r requirements.txt

# Set OpenAI API key
export OPENAI_API_KEY='your-api-key-here'  # Linux/Mac
$env:OPENAI_API_KEY='your-api-key-here'    # Windows PowerShell
```

### Run V1: Batch Agent

```bash
cd v1_batch_agent
python agent.py
```

Processes 3 test tickets from `sample_tickets.json` and generates `triage_results.json`.

### Run V2: Conversational Agent

```bash
cd v2_conversational_agent
python chat_agent.py
```

Launches interactive terminal chat interface. Type naturally and use `exit` to quit.

---

## Comparison Table

| Feature | V1: Batch Agent | V2: Conversational Agent |
|---------|-----------------|--------------------------|
| **Interface** | One-shot batch processing | Interactive terminal chat |
| **Input** | JSON file with tickets | User typing messages |
| **Output** | Structured JSON results | Natural language responses |
| **Context** | Single ticket at a time | Full conversation history |
| **Memory** | None (stateless) | Session-based (stateful) |
| **Tone** | Analytical, structured | Empathetic, conversational |
| **System Prompt** | JSON output instructions | Natural language guidance |
| **Escalation** | Post-analysis recommendation | Real-time proactive escalation |
| **Use Case** | Bulk processing, reporting | Customer-facing live support |
| **Entry Point** | `agent.py` | `chat_agent.py` |
| **Code Structure** | Single-file processor | Modular (core + interface) |

---

## Directory Structure

```
/
├── README.md                          # This file
├── requirements.txt                   # Shared dependencies
├── .env                              # OpenAI API key (not in git)
├── .gitignore                        # Ignore .env, results, etc.
│
├── v1_batch_agent/                   # ← Version 1
│   ├── agent.py                      # Batch processing logic
│   ├── tools.py                      # Tool implementations
│   ├── system_prompt.txt             # Batch triage prompt (JSON output)
│   ├── knowledge_base.json           # Mock KB articles
│   ├── sample_tickets.json           # 3 test tickets (multi-message)
│   └── README.md                     # V1 documentation
│
└── v2_conversational_agent/          # ← Version 2
    ├── chat_agent.py                 # Interactive terminal interface
    ├── agent_core.py                 # Reusable conversation engine
    ├── tools.py                      # Tool implementations
    ├── system_prompt.txt             # Conversational prompt (natural language)
    ├── knowledge_base.json           # Mock KB articles
    └── README.md                     # V2 documentation
```

---

## Version Details

### V1: Batch Processing Agent

**Purpose**: Original batch implementation for baseline comparison and evaluation

**Workflow**:
1. Load tickets from `sample_tickets.json`
2. Process each ticket through OpenAI with function-calling
3. Use tools to gather context (customer history, KB, system status)
4. Generate structured JSON triage analysis
5. Save results to `triage_results.json`

**Key Characteristics**:
- ✅ Simple one-time execution
- ✅ Structured JSON output for downstream systems
- ✅ Testable with deterministic results
- ✅ Fast batch processing

**Files**: 280-line `agent.py`, shared tools, JSON data

**Output Example**:
```json
{
  "ticket_id": "t1",
  "urgency": "critical",
  "sentiment": "angry",
  "recommended_team": "billing",
  "recommended_action": "escalate_to_human",
  "_metadata": {"tool_calls": 2, "iterations": 2}
}
```

[📖 Full V1 Documentation](v1_batch_agent/README.md)

---

### V2: Interactive Conversational Agent

**Purpose**: New interactive chat assistant for real-time customer support

**Workflow**:
1. User launches interactive session (`python chat_agent.py`)
2. Configure customer profile (ID, plan, region)
3. Type messages naturally in terminal
4. Agent maintains conversation history
5. Agent proactively uses tools transparently
6. Agent responds with empathy and natural language
7. Agent continuously assesses urgency and escalates when needed

**Key Characteristics**:
- ✅ Natural language interaction
- ✅ Full conversation memory
- ✅ Empathetic, customer-facing tone
- ✅ Real-time proactive escalation
- ✅ Commands: exit, clear, help, status

**Files**: 260-line `chat_agent.py`, 130-line `agent_core.py`, shared tools

**Example Interaction**:
```
You: My platform is returning 500 errors, our client demo starts in 1 hour!

Agent: I'm escalating this to our infrastructure team immediately. I can see 
you're on our Enterprise plan with 50 seats, and our systems show degraded 
performance in the Asia-Pacific region right now...
```

[📖 Full V2 Documentation](v2_conversational_agent/README.md)

---

## Shared Components

Both versions use the same:

### Tools (Function-Calling)

**search_knowledge_base(query: str)**
- Searches mock knowledge base with weighted keyword matching
- Tags: 0.5, Title: 0.3, Content: 0.1
- Returns relevant KB articles

**check_customer_history(customer_id: str)**
- Returns customer account details
- Fields: plan, billing_issues, open_tickets, lifetime_spend, account_age_months, seats

**check_system_status(region: str)**
- Returns system health for region
- Regions: global, us-east, eu-west, asia-pacific
- Simulated degraded status for Asia-Pacific

### Knowledge Base

6 mock KB articles covering:
- Free plan upgrade process (kb-001)
- Billing charge disputes (kb-002)
- 500 Internal Server Errors (kb-003)
- Dark mode feature (kb-004)
- Export functionality (kb-005)
- Account security (kb-006)

### Customer Data

4 mock customers:
- `cust_free_001` - Free plan, 2 billing issues
- `cust_pro_001` - Pro plan, $1200 spent
- `cust_enterprise_001` - Enterprise, 50 seats
- `cust_enterprise_thai` - Enterprise, Asia-Pacific

---

## Dependencies

```
openai>=1.0.0      # OpenAI API client
pytest>=7.0.0      # Testing (V1 has test suite)
python-dotenv>=1.0.0  # Environment variable loading
```

Install:
```bash
pip install -r requirements.txt
```

---

## Configuration

Create `.env` file in root:
```bash
OPENAI_API_KEY=your-api-key-here
```

Or set environment variable directly:
```bash
export OPENAI_API_KEY='your-api-key-here'  # Linux/Mac
$env:OPENAI_API_KEY='your-api-key-here'    # Windows
```

---

## Use Cases

### When to Use V1 (Batch Agent)

- **Testing & Evaluation**: Deterministic results for comparison
- **Bulk Processing**: Process many tickets at once
- **Reporting**: Generate structured triage reports
- **Integration**: Feed results to downstream systems
- **Performance Benchmarking**: Measure processing speed

### When to Use V2 (Conversational Agent)

- **Customer Support**: Real-time live chat assistance
- **Multi-Turn Problem Solving**: Complex issues requiring back-and-forth
- **Empathetic Interaction**: Customer-facing conversations
- **Contextual Escalation**: Escalate with full conversation history
- **Building Conversational AI**: Framework for chat-based agents

---

## Testing

### V1 Testing

```bash
cd v1_batch_agent
python agent.py

# Expected: Process 3 tickets successfully
# Output: triage_results.json
```

Sample tickets include:
- **t1**: Free plan billing crisis (critical urgency)
- **t2**: Enterprise 500 errors in Thai (critical urgency)
- **t3**: Pro plan dark mode inquiry (medium urgency)

### V2 Testing

```bash
cd v2_conversational_agent
python chat_agent.py

# Or with verbose mode to see tool calls:
python chat_agent.py --verbose
```

Try test scenarios:
- Enterprise customer with urgent issue → Should escalate
- Free plan customer with simple question → Helpful response
- Type "status" → See session info
- Type "clear" → Reset conversation
- Type "exit" → End session

---

## Architecture Decisions

### Why Two Versions?

1. **Clear Comparison**: Reviewers can test both approaches side-by-side
2. **Different Use Cases**: Batch vs interactive serve different needs
3. **Baseline vs Enhancement**: V1 shows original, V2 shows evolution
4. **Independent Execution**: Both fully functional standalone

### Why Separate Directories?

1. **Isolation**: No shared mutable state
2. **Testability**: Each version runs independently
3. **Clarity**: Clear mental model for reviewers
4. **Flexibility**: Can deploy versions separately

### Why Duplicate Files?

Files like `tools.py` and `knowledge_base.json` are duplicated because:
- Each version is **completely standalone**
- No cross-directory imports needed
- Easier to deploy independently
- Prevents accidental coupling

---

## Evolution History

1. **Phase 1**: JavaScript LLM orchestration prototype
2. **Phase 2**: Python batch triage agent for assignment
3. **Phase 3**: Multi-message conversation thread support
4. **Phase 4**: Comprehensive documentation and evaluation
5. **Phase 5**: Added interactive mode alongside batch
6. **Phase 6** (Current): Split into two independent versions

---

## Key Technologies

- **OpenAI API**: GPT-4o-mini with function-calling
- **Python 3.8+**: Modern Python with type hints
- **Function-Calling**: Tool execution via OpenAI function-calling
- **JSON Schema**: Structured tool definitions
- **Terminal UI**: Interactive command-line interface

---

## Repository Purpose

This repository demonstrates:

✅ **Function-Calling Mastery**: Effective use of OpenAI tools  
✅ **Two Paradigms**: Batch processing vs conversational AI  
✅ **Production-Ready Code**: Error handling, logging, documentation  
✅ **Clear Evolution**: From simple batch → sophisticated chat  
✅ **Comparison Framework**: Side-by-side evaluation capability  

---

## Getting Help

### V1 Issues
- Check [v1_batch_agent/README.md](v1_batch_agent/README.md)
- Verify `sample_tickets.json` exists
- Check API key in `.env`

### V2 Issues
- Check [v2_conversational_agent/README.md](v2_conversational_agent/README.md)
- Try verbose mode: `python chat_agent.py --verbose`
- Type `help` during session

### General Issues
- Verify Python 3.8+: `python --version`
- Verify dependencies: `pip list | grep openai`
- Check API key: `echo $OPENAI_API_KEY`

---

## License

MIT License - See individual version directories for details

---

## Contact

For questions about this implementation, consult the README files in each version directory or review the system prompts for behavioral details.

**V1**: [v1_batch_agent/README.md](v1_batch_agent/README.md)  
**V2**: [v2_conversational_agent/README.md](v2_conversational_agent/README.md)

---

**Repository Status**: ✅ Two-version structure complete  
**V1 Status**: ✅ Batch processing (baseline)  
**V2 Status**: ✅ Interactive conversational (enhancement)

---

## 📁 Old Structure (Archived)

For historical context, the previous single-directory structure included:
AI Agent OOCA/
├── agent.py                 # Batch triage engine (processes sample_tickets.json)
├── chat_agent.py            # 🆕 Interactive chat mode (terminal-based conversational UI)
├── tools.py                 # Tool implementations (KB search, customer history, system status)
├── system_prompt.txt        # System prompt for batch triage mode
├── system_prompt_chat.txt   # 🆕 System prompt for interactive chat mode
├── knowledge_base.json      # Mock KB data (6 articles)
├── sample_tickets.json      # 3 test tickets with multi-message conversations
├── requirements.txt         # Python dependencies
├── test_agent.py            # Pytest test suite (25 tests)
├── .env                     # Environment variables (OPENAI_API_KEY - create this!)
├── .gitignore               # Git ignore patterns
├── README.md                # This file
├── TOOL_DEFINITIONS.md      # OpenAI function schemas and implementation details
└── PRODUCTION_BRIEF.md      # Architecture decisions and production evaluation
```

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- OpenAI API key (get one at https://platform.openai.com)

### Setup Steps

1. **Clone or Download the Project**
   ```bash
   cd "AI Agent OOCA"
   ```

2. **Create Virtual Environment** (Recommended)
   ```bash
   # Windows PowerShell
   python -m venv venv
   venv\Scripts\activate
   
   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set OpenAI API Key**
   
   Create a `.env` file in the project root:
   ```bash
   OPENAI_API_KEY=sk-your-actual-api-key-here
   ```
   
   Or set as environment variable:
   ```bash
   # Windows PowerShell
   $env:OPENAI_API_KEY = "sk-your-actual-api-key-here"
   
   # macOS/Linux
   export OPENAI_API_KEY="sk-your-actual-api-key-here"
   ```

## 💻 Usage

### Mode 1: Batch Triage Mode

Process all sample tickets from JSON file:

```bash
python agent.py
```

**What it does:**
- Loads tickets from `sample_tickets.json`
- Processes each ticket through the triage system
- Calls tools to gather context
- Generates structured triage reports
- Saves results to `triage_results.json`

**Expected Output:**
```
######################################################################
# Support Ticket Triage Agent
# Processing 3 tickets
######################################################################

======================================================================
Processing Ticket: t1
======================================================================
Customer: cust_free_001
Plan: Free
Region: Global
Messages: 4 messages over 3 hours

[Conversation Thread]
  [3 hours ago] My payment failed when I tried to upgrade to Pro. Can you check what's wrong?
  [2 hours ago] I tried again with a different card. Now I see TWO pending charges...
  [1 hour ago] Okay this is getting ridiculous. Just checked my bank app - I have THREE charges...
  [just now] HELLO?? Is anyone there??? I need this fixed NOW. Presentation in 2 hours...

[Iteration 1] Calling OpenAI API...
[Tools] Model requested 3 tool call(s)
  → Calling check_customer_history with args: {'customer_id': 'cust_free_001'}
  ← Result: {
      "customer_id": "cust_free_001",
      "plan": "free",
      "billing_issues": ["multiple_pending_charges", "failed_upgrade"],
      ...
    }
  → Calling search_knowledge_base with args: {'query': 'pending charges billing'}
  ← Result: [
      {"id": "kb-002", "title": "Pending Charges Issue", "score": 1.0},
      ...
    ]
  → Calling search_knowledge_base with args: {'query': 'upgrade failed payment'}
  ← Result: [...]

[Iteration 2] Calling OpenAI API...
[Final Response] Model completed analysis
[Tools Called] Total: 3

[Result Summary]
  Urgency: high
  Team: billing
  Action: escalate_to_human
  Sentiment: frustrated
  Issue Type: billing
  Key Points: Escalating frustration, multiple pending charges, 2-hour deadline

======================================================================
Processing Ticket: t2
======================================================================
...

[Saved] Results written to triage_results.json

######################################################################
# Processing Complete
######################################################################
Total tickets processed: 3
Successful: 3
```

---

### Mode 2: Interactive Chat Mode 🆕

Start a conversational support session:

```bash
python chat_agent.py
```

**What it does:**
- Launches an interactive terminal-based chat interface
- Maintains conversation context across multiple turns
- Uses the same tools (KB search, customer history, system status)
- Provides natural language responses
- Allows continuous conversation until you type `exit`

**Example Session:**

```
======================================================================
  SUPPORT CHAT ASSISTANT
======================================================================

Welcome! I'm your AI support assistant.
I can help you with:
  • Technical issues and errors
  • Billing and account questions
  • Feature requests and product questions
  • General support inquiries

I have access to:
  ✓ Knowledge base with solutions
  ✓ Customer account information
  ✓ Real-time system status

Type 'exit' or 'quit' to end the conversation.
Type 'clear' to start a new conversation.
Type 'help' for more options.
======================================================================

Session Setup (press Enter to use defaults)
----------------------------------------------------------------------
Customer ID [demo_user_001]: cust_pro_007
Plan (Free/Pro/Enterprise) [Free]: Pro
Region (Global/USA/Europe/Asia) [Global]: USA

✓ Session created for cust_pro_007 (Pro plan, USA region)

You can start chatting now!

You: Hi, I'm having trouble accessing my dashboard. It keeps showing error 500.
    {"when": "1.5 hours ago", "text": "ลองหลายเครื่องแล้ว... เพื่อนร่วมงานก็เข้าไม่ได้"},
    {"when": "45 minutes ago", "text": "ลูกค้าโวยเข้ามา มี demo บ่ายนี้ deal อาจจะหลุด"},
    {"when": "just now", "text": "status.company.com บอก operational แต่ใช้ไม่ได้ region Asia มีปัญหาหรือเปล่า?"}
  ]
}
```
**Conversation Pattern:** Technical issue → tested across browsers → business impact (demo today) → questions infrastructure

**Expected Classification:**
- Urgency: **critical** (enterprise + platform issue + demo today + Asia region degraded)
- Issue Type: **bug** or **performance**
- Team: **infrastructure**
- Sentiment: **frustrated**
- Action: **escalate_to_human**

### Ticket t3: Pro Feature Inquiry (4 messages over 2 days)
```json
{
  "ticket_id": "t3",
  "customer_id": "cust_pro_007",
  "plan": "Pro",
  "region": "USA",
  "messages": [
    {"when": "2 days ago", "text": "Does your platform support dark mode?"},
    {"when": "1 day ago", "text": "I'm on Pro plan but can't find the dark mode toggle."},
    {"when": "12 hours ago", "text": "Is this feature only available on Enterprise?"},
    {"when": "just now", "text": "Would love this feature! My team works late nights."}
  ]
}
```
**Conversation Pattern:** Polite question → investigating feature → checking plan requirements → enhancement suggestion

**Expected Classification:**
- Urgency: **low** or **medium** (no deadline, polite tone, feature question)
- Issue Type: **feature_request**
- Team: **product**
- Sentiment: **neutral**
- Action: **route_specialist** or **auto_respond**

## 🔧 Architecture

### Function-Calling Workflow

```
1. Load system prompt + ticket details
       ↓
2. Parse multi-message conversation thread
   - Join messages chronologically with timestamps
   - Build full conversation context
       ↓
3. Send to OpenAI with tool definitions
       ↓
4. Model analyzes conversation and requests tool calls
   ├─→ check_customer_history(customer_id)
   ├─→ search_knowledge_base(query)
   └─→ check_system_status(region)
       ↓
5. Execute tools and return results
       ↓
6. Model processes tool outputs + conversation escalation
       ↓
7. Model returns final JSON analysis
       ↓
8. Parse and validate JSON
       ↓
9. Apply safety overrides
       ↓
10. Return triage result with metadata
```

### Tool Definitions

The agent has access to 3 tools defined in OpenAI function-calling format:

**1. search_knowledge_base(query)**
- Searches internal KB for solutions
- Returns: Top 3 matches with relevance scores (0.0-1.0)
- Algorithm: Keyword matching with weighted scoring (tags > title > content)

**2. check_customer_history(customer_id)**
- Retrieves customer account details
- Returns: Plan type, billing issues, open tickets, lifetime spend
- Mock data includes: free, pro, and enterprise customers

**3. check_system_status(region)**
- Checks system health by region
- Returns: Operational status, incidents, affected services
- Mock data: Asia is degraded, others operational

### Safety Override Rules

Applied **after** model analysis:

1. **Enterprise + Platform Issue → Critical**
   - If `customer.plan == "enterprise"` AND `issue involves platform/infrastructure`
   - Then: `urgency = "critical"`, `action = "escalate_to_human"`

2. **Time-Sensitive Keywords → High/Critical**
   - If message contains: "2 hours", "deadline", "urgent", "emergency", "demo"
   - Then: Increase urgency to at least "high"

3. **System Degradation → Infrastructure Team**
   - If `system_status.status == "degraded"` for customer's region
   - Then: Route to infrastructure, note in key_points

4. **Multiple Billing Issues → Escalate**
   - If `customer.billing_issues.length > 1`
   - Then: Set urgency to at least "high", route to billing, escalate to human

## 🔌 Extending the Agent

### Adding a New Tool

1. **Implement the tool function** in `tools.py`:
   ```python
   def check_feature_flags(customer_id: str) -> Dict[str, Any]:
       """Check which features are enabled for a customer."""
       # Implementation here
       return {"beta_features": ["dark_mode", "api_v2"]}
   ```

2. **Add OpenAI function definition** in `tools.py`:
   ```python
   TOOL_DEFINITIONS.append({
       "type": "function",
       "function": {
           "name": "check_feature_flags",
           "description": "Check which beta features are enabled for a customer",
           "parameters": {
               "type": "object",
               "properties": {
                   "customer_id": {
                       "type": "string",
                       "description": "Customer ID to check"
                   }
               },
               "required": ["customer_id"]
           }
       }
   })
   ```

3. **Register in function mapping**:
   ```python
   TOOL_FUNCTIONS["check_feature_flags"] = check_feature_flags
   ```

4. **Update system prompt** to instruct model when to use the new tool

### Adding New Urgency Criteria

Edit `system_prompt.txt` to add custom urgency rules:

```
## Additional Urgency Rules:

- Data loss mentions → critical
- Security vulnerability → critical
- Customers with >$100k spend → minimum high urgency
- Weekend requests → reduce urgency by one level
```

### Integrating Real Data Sources

Replace mock data in `tools.py`:

```python
def check_customer_history(customer_id: str) -> Dict[str, Any]:
    """Get customer history from real database."""
    import psycopg2
    
    conn = psycopg2.connect(DATABASE_URL)
    cursor = conn.execute(
        "SELECT plan, billing_issues, open_tickets FROM customers WHERE id = %s",
        (customer_id,)
    )
    row = cursor.fetchone()
    
    return {
        "customer_id": customer_id,
        "plan": row[0],
        "billing_issues": row[1],
        "open_tickets": row[2]
    }
```

## ⚠️ What Could Go Wrong

### Common Issues

1. **API Key Not Set**
   ```
   ❌ ERROR: OPENAI_API_KEY environment variable not set
   ```
   **Fix**: Set API key in `.env` file or environment

2. **JSON Parsing Errors**
   - Model returns malformed JSON or wraps it in markdown
   - **Fix**: Agent already handles ````json` code blocks
   - If persistent, adjust temperature or add more examples to system prompt

3. **Tool Calls Not Happening**
   - Model returns final answer without calling tools
   - **Fix**: Strengthen system prompt instructions, use `tool_choice="required"`

4. **Rate Limiting**
   - Too many API calls in short time
   - **Fix**: Add retry logic with exponential backoff, or batch tickets

5. **Unexpected Urgency Classifications**
   - Model disagrees with expected urgency
   - **Fix**: Refine system prompt rules, add more examples, or implement stronger safety overrides

### Debugging

Enable verbose mode in tests:
```python
result = triage_ticket(ticket, verbose=True)
```

Check raw API responses:
```python
# In agent.py, add logging
print(f"Raw API response: {response_message.content}")
```

## 📊 Evaluation in Production

### Metrics to Track

1. **Classification Accuracy**
   - % of tickets correctly classified by urgency
   - Measure against human labels
   - Target: >90% accuracy

2. **Routing Accuracy**
   - % of tickets routed to correct team
   - Track reassignments
   - Target: >85% accuracy

3. **Tool Call Efficiency**
   - Average number of tool calls per ticket
   - Latency per tool call
   - Target: 2-3 calls, <500ms each

4. **Customer Satisfaction**
   - CSAT scores for triaged tickets
   - Time to resolution
   - Escalation rate

5. **Cost Metrics**
   - API cost per ticket
   - Tokens used per triage
   - Cost vs. manual triage savings

### A/B Testing

```python
# Route 50% to AI triage, 50% to manual
if random.random() < 0.5:
    result = triage_ticket(ticket)
else:
    result = manual_triage_queue.add(ticket)

# Compare metrics
track_metric("resolution_time", result.time_to_resolve)
track_metric("customer_satisfaction", result.csat_score)
```

### Monitoring

```python
# Log all triage decisions
logger.info({
    "ticket_id": ticket_id,
    "urgency": result["urgency"],
    "team": result["recommended_team"],
    "confidence": result["confidence"],
    "tool_calls": result["_metadata"]["tool_calls"],
    "latency_ms": latency
})

# Alert on low confidence
if result["confidence"] < 0.7:
    send_alert(f"Low confidence triage: {ticket_id}")
```

### Continuous Improvement

1. **Collect Human Feedback**
   - "Was this classification correct? Y/N"
   - Store corrections in database

2. **Retrain/Refine**
   - Adjust system prompt based on failure patterns
   - Add edge cases to knowledge base
   - Fine-tune if dataset is large enough

3. **Version Control**
   - Track system prompt versions
   - Compare performance across versions
   - Rollback if regression detected

## 🧪 Testing Strategy

### Unit Tests (No API Calls)
- Tool functions work correctly
- JSON structure validation
- Enum values are valid

### Integration Tests (With API)
- Full triage workflow
- Tool calling behavior
- Expected classifications for golden tickets

### Regression Tests
- Ensure changes don't break existing classifications
- Test with historical tickets
- Validate safety overrides still apply

## 📝 Code Quality

- **Readable**: Clear variable names, docstrings, type hints
- **Maintainable**: Modular design, separation of concerns
- **Extensible**: Easy to add tools, rules, and ticket types
- **Tested**: 25 tests covering structure, logic, conversation analysis, and edge cases
- **Production-Ready**: Error handling, logging, environment config, safety overrides
- **Well-Documented**: README, TOOL_DEFINITIONS.md, PRODUCTION_BRIEF.md with architecture decisions and evaluation strategies

## 📄 License

MIT

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-tool`)
3. Add tests for new functionality
4. Ensure all tests pass (`pytest test_agent.py -v`)
5. Submit a pull request

## 📞 Support

For questions or issues:
- Review this README thoroughly
- Check test output for validation errors
- Examine `triage_results.json` for detailed outputs
- Verify API key and environment setup

---

**Built with OpenAI's GPT-4o-mini and function-calling API** | **Python 3.8+** | **Fully Tested**
