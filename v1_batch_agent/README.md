# V1: Batch Ticket Triage Agent

## Overview

This is the **original batch processing version** of the Support Ticket Triage Agent. It processes multiple tickets from a JSON file in one run and generates structured triage reports.

## Purpose

- Baseline implementation for comparison
- Simple evaluation and testing
- Batch processing of support tickets
- Structured JSON output for downstream systems

## How It Works

1. Loads tickets from `sample_tickets.json`
2. Processes each ticket through OpenAI with function-calling
3. Calls tools to gather context:
   - `check_customer_history()` - Customer account details
   - `search_knowledge_base()` - Relevant KB articles
   - `check_system_status()` - System health by region
4. Generates structured JSON triage analysis
5. Saves results to `triage_results.json`

## Usage

### Prerequisites

```bash
# Set OpenAI API key
export OPENAI_API_KEY='your-api-key-here'  # Linux/Mac
$env:OPENAI_API_KEY='your-api-key-here'    # Windows
```

### Run

```bash
cd v1_batch_agent
python agent.py
```

### Output

```
######################################################################
# V1: Batch Ticket Triage Agent
# Processing 3 tickets
######################################################################

======================================================================
Processing Ticket: t1
======================================================================
Customer: cust_free_001
Plan: Free
Region: Global
Messages: 4

[Iteration 1] Calling OpenAI API...
[Tools] Model requested 2 tool call(s)
  → Calling check_customer_history with args: {'customer_id': 'cust_free_001'}
  ← Result: {...}
  → Calling search_knowledge_base with args: {'query': 'billing'}
  ← Result: [...]

[Final Response] Model completed analysis
[Tools Called] Total: 2

[Result Summary]
  Urgency: critical
  Team: billing
  Action: escalate_to_human
  Sentiment: angry
  Issue Type: billing

...

[Saved] Results written to triage_results.json
```

## Sample Tickets

The system processes 3 test tickets:

### t1: Free Plan Billing Crisis
- 4 messages over 3 hours
- Multiple pending charges
- 2-hour deadline
- Expected: critical urgency, billing team

### t2: Enterprise Platform Outage (Thai)
- 4 messages in Thai language
- 500 errors in Asia region
- Client demo today
- Expected: critical urgency, infrastructure team

### t3: Pro Feature Inquiry
- 4 messages over 2 days
- Dark mode feature question
- Polite tone
- Expected: medium urgency, product team

## Output Format

```json
{
  "ticket_id": "t1",
  "urgency": "critical",
  "confidence": 0.95,
  "sentiment": "angry",
  "product": "platform",
  "issue_type": "billing",
  "key_points": [
    "Multiple pending charges",
    "Presentation in 2 hours"
  ],
  "recommended_action": "escalate_to_human",
  "recommended_team": "billing",
  "kb_matches": ["kb-002", "kb-001"],
  "_metadata": {
    "tool_calls": 2,
    "iterations": 2
  }
}
```

## Tools Available

- **search_knowledge_base(query)** - Keyword search with weighted scoring
- **check_customer_history(customer_id)** - Account details and history
- **check_system_status(region)** - Regional system health check

## Files

- `agent.py` - Main batch processing logic
- `tools.py` - Tool implementations
- `system_prompt.txt` - Triage system prompt (JSON output)
- `knowledge_base.json` - Mock KB articles (6 entries)
- `sample_tickets.json` - Test tickets (3 tickets)
- `README.md` - This file

## Characteristics

✅ **Simple** - One-time execution, straightforward flow  
✅ **Structured** - JSON output for downstream processing  
✅ **Testable** - Deterministic results for evaluation  
✅ **Fast** - Batch processing of multiple tickets  

## Comparison to V2

| Feature | V1 Batch | V2 Conversational |
|---------|----------|-------------------|
| Interface | One-shot batch | Interactive chat |
| Input | JSON file | User typing |
| Output | Structured JSON | Natural language |
| Context | Single ticket | Full conversation |
| Use Case | Bulk processing | Real-time support |

## When to Use V1

- Testing and evaluation
- Bulk ticket processing
- Generating triage reports
- Integration with downstream systems
- Performance benchmarking

---

**Status**: ✅ Original implementation  
**Mode**: Batch processing  
**Output**: Structured JSON
