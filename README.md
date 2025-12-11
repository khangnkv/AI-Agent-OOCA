# Support Ticket Triage Agent

A production-ready AI agent that automatically triages customer support tickets using OpenAI's GPT-4 with function-calling. The agent intelligently analyzes tickets, calls tools to gather context, classifies urgency and sentiment, and provides routing recommendations.

## 🎯 Features

- **OpenAI Function-Calling**: Uses GPT-4o-mini with proper tool/function calling patterns
- **Multi-Message Conversation Analysis**: Processes entire conversation threads to detect escalation patterns and urgency changes over time
- **Smart Tool Usage**: Automatically calls 2-3 tools per ticket (KB search, customer history, system status)
- **Urgency Classification**: critical/high/medium/low based on business impact, customer tier, deadlines, and conversation escalation
- **Team Routing**: Routes to billing, infrastructure, product, security, or support teams
- **Sentiment Analysis**: Detects angry, frustrated, neutral, or happy customer sentiment across conversation history
- **Safety Overrides**: Enterprise + infrastructure issues automatically escalate to critical
- **Fully Tested**: 25+ pytest tests validating structure, enums, and golden label classifications

## 📁 Project Structure

```
AI Agent OOCA/
├── agent.py                 # Main orchestration engine with OpenAI function-calling
├── tools.py                 # Tool implementations (KB search, customer history, system status)
├── system_prompt.txt        # Detailed system prompt with conversation analysis rules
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

### Run the Agent

Process all 3 sample tickets:

```bash
python agent.py
```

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

### Run Tests

Execute the full test suite:

```bash
pytest test_agent.py -v
```

**Test Coverage (25 tests):**
- ✅ Tool execution (search KB, check customer, check system status)
- ✅ JSON structure validation
- ✅ Required keys present (ticket_id, urgency, confidence, sentiment, etc.)
- ✅ Enum value validation (urgency, sentiment, issue_type, recommended_action, recommended_team)
- ✅ Confidence score range (0.0-1.0)
- ✅ Urgency classification for all 3 sample tickets (handles multi-message escalation)
- ✅ Team routing validation
- ✅ Tool call count (minimum 2 per ticket)
- ✅ Conversation analysis and escalation pattern detection

**Quick test:**
```bash
pytest test_agent.py -v -k "test_ticket_t1"
```

### Test Individual Tools

Test tools without API calls:

```bash
python tools.py
```

Output:
```
=== Testing Tools ===

1. Search Knowledge Base:
   Query: 'pending charges billing'
   - kb-002: Pending Charges Issue (score: 1.0)
   - kb-001: Billing Overview (score: 0.5)

2. Check Customer History:
   Customer: cust_ent_123, Plan: enterprise, Issues: ['multiple_pending_charges', ...]

3. Check System Status - Asia:
   Region: Asia, Status: degraded
   Incident: High latency and intermittent 500 errors detected

4. Check System Status - Europe:
   Region: Europe, Status: operational
```

## 📋 Sample Tickets

The project includes 3 test tickets with **multi-message conversation threads** showing escalation patterns:

### Ticket t1: Free Plan Billing Crisis (4 messages over 3 hours)
```json
{
  "ticket_id": "t1",
  "customer_id": "cust_free_001",
  "plan": "Free",
  "region": "Global",
  "messages": [
    {"when": "3 hours ago", "text": "My payment failed when I tried to upgrade..."},
    {"when": "2 hours ago", "text": "TWO pending charges but still Free plan??"},
    {"when": "1 hour ago", "text": "THREE charges of $29.99 now. None refunded."},
    {"when": "just now", "text": "HELLO?? Presentation in 2 hours. Fix NOW or disputing all charges."}
  ]
}
```
**Conversation Pattern:** Escalates from polite question → confused → frustrated → angry with deadline pressure

**Expected Classification:**
- Urgency: **high** or **critical** (multiple billing issues, 2-hour deadline, escalating frustration)
- Issue Type: **billing**
- Team: **billing**
- Sentiment: **frustrated** or **angry**
- Action: **escalate_to_human**

### Ticket t2: Enterprise Platform Outage in Thai (4 messages over 2 hours)
```json
{
  "ticket_id": "t2",
  "customer_id": "cust_ent_123",
  "plan": "Enterprise",
  "seats": 45,
  "region": "Asia",
  "messages": [
    {"when": "2 hours ago", "text": "ระบบเข้าไม่ได้ครับ ขึ้น error 500"},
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
