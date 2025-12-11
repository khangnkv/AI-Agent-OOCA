# Support Ticket Triage Agent

A production-ready AI agent that automatically triages customer support tickets using OpenAI's GPT-4 with function-calling. The agent intelligently analyzes tickets, calls tools to gather context, classifies urgency and sentiment, and provides routing recommendations.

## 🎯 Features

- **OpenAI Function-Calling**: Uses GPT-4o-mini with proper tool/function calling patterns
- **Smart Tool Usage**: Automatically calls 2-3 tools per ticket (KB search, customer history, system status)
- **Urgency Classification**: critical/high/medium/low based on business impact, customer tier, and deadlines
- **Team Routing**: Routes to billing, infrastructure, product, security, or support teams
- **Sentiment Analysis**: Detects angry, frustrated, neutral, or happy customer sentiment
- **Safety Overrides**: Enterprise + infrastructure issues automatically escalate to critical
- **Fully Tested**: 30+ pytest tests validating structure, enums, and golden label classifications

## 📁 Project Structure

```
AI Agent OOCA/
├── agent.py                 # Main orchestration engine with OpenAI function-calling
├── tools.py                 # Tool implementations (KB search, customer history, system status)
├── system_prompt.txt        # Detailed system prompt with rules and workflow
├── knowledge_base.json      # Mock KB data (6 articles)
├── sample_tickets.json      # 3 test tickets (t1, t2, t3)
├── requirements.txt         # Python dependencies
├── test_agent.py            # Pytest test suite (30+ tests)
├── .env                     # Environment variables (OPENAI_API_KEY)
└── README.md                # This file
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
Customer: cust_ent_123
Subject: URGENT: Multiple pending charges on enterprise account
Region: USA

[Iteration 1] Calling OpenAI API...
[Tools] Model requested 2 tool call(s)
  → Calling check_customer_history with args: {'customer_id': 'cust_ent_123'}
  ← Result: {
      "customer_id": "cust_ent_123",
      "plan": "enterprise",
      "billing_issues": ["multiple_pending_charges", "duplicate_invoice"],
      ...
    }
  → Calling search_knowledge_base with args: {'query': 'pending charges billing'}
  ← Result: [
      {"id": "kb-002", "title": "Pending Charges Issue", "score": 1.0},
      ...
    ]

[Iteration 2] Calling OpenAI API...
[Final Response] Model completed analysis
[Tools Called] Total: 2

[Result Summary]
  Urgency: critical
  Team: billing
  Action: escalate_to_human
  Sentiment: frustrated
  Issue Type: billing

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

**Test Coverage:**
- ✅ Tool execution (search KB, check customer, check system status)
- ✅ JSON structure validation
- ✅ Required keys present
- ✅ Enum value validation (urgency, sentiment, issue_type, etc.)
- ✅ Confidence score range (0.0-1.0)
- ✅ Urgency classification for all 3 sample tickets
- ✅ Team routing validation
- ✅ Tool call count (minimum 2 per ticket)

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

The project includes 3 test tickets with expected classifications:

### Ticket t1: Enterprise Billing Crisis
```json
{
  "ticket_id": "t1",
  "customer_id": "cust_ent_123",
  "subject": "URGENT: Multiple pending charges on enterprise account",
  "message": "We have been charged 5 times... needs to be resolved within 2 hours..."
}
```
**Expected Classification:**
- Urgency: **critical** (2-hour deadline, enterprise customer, billing issues)
- Issue Type: **billing**
- Team: **billing**
- Sentiment: **frustrated**
- Action: **escalate_to_human**

### Ticket t2: Enterprise Platform Outage
```json
{
  "ticket_id": "t2",
  "customer_id": "cust_ent_456",
  "subject": "Critical: Platform returning 500 errors across all services",
  "message": "Our entire team is unable to access... client demo this afternoon..."
}
```
**Expected Classification:**
- Urgency: **critical** (enterprise + platform issue + client demo)
- Issue Type: **bug** or **performance**
- Team: **infrastructure**
- Sentiment: **angry**
- Action: **escalate_to_human**

### Ticket t3: Pro Feature Request
```json
{
  "ticket_id": "t3",
  "customer_id": "cust_pro_007",
  "subject": "Question about dark mode feature",
  "message": "Does your platform support dark mode?... no rush. Thanks!"
}
```
**Expected Classification:**
- Urgency: **low** or **medium** (no urgency, feature question)
- Issue Type: **feature_request**
- Team: **product**
- Sentiment: **neutral**
- Action: **auto_respond** or **route_specialist**

## 🔧 Architecture

### Function-Calling Workflow

```
1. Load system prompt + ticket details
       ↓
2. Send to OpenAI with tool definitions
       ↓
3. Model analyzes and requests tool calls
   ├─→ check_customer_history(customer_id)
   ├─→ search_knowledge_base(query)
   └─→ check_system_status(region)
       ↓
4. Execute tools and return results
       ↓
5. Model processes tool outputs
       ↓
6. Model returns final JSON analysis
       ↓
7. Parse and validate JSON
       ↓
8. Return triage result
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
- **Tested**: 30+ tests covering structure, logic, and edge cases
- **Production-Ready**: Error handling, logging, environment config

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
