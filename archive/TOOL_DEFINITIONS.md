# Tool Definitions - Schema & Implementation

## Overview
This document provides the complete OpenAI function-calling schemas and implementation details for all tools used in the Support Ticket Triage Agent.

---

## Tool 1: search_knowledge_base

### OpenAI Function Schema
```json
{
  "type": "function",
  "function": {
    "name": "search_knowledge_base",
    "description": "Search the internal knowledge base for articles related to a query. Returns relevant KB articles with relevance scores. Use this to find existing solutions or documentation.",
    "parameters": {
      "type": "object",
      "properties": {
        "query": {
          "type": "string",
          "description": "The search query with keywords from the ticket (e.g., 'pending charges billing', '500 error platform', 'dark mode feature')"
        }
      },
      "required": ["query"]
    }
  }
}
```

### Implementation Details

**Function Signature:**
```python
def search_knowledge_base(query: str) -> List[Dict[str, Any]]
```

**Algorithm:**
1. Load KB entries from `knowledge_base.json`
2. Tokenize query into words (lowercase, split by spaces)
3. For each KB entry, calculate relevance score:
   - Tag matches: weight = 0.5
   - Title matches: weight = 0.3
   - Content matches: weight = 0.1
4. Normalize score by query word count
5. Sort by score (descending)
6. Return top 3 matches

**Scoring Formula:**
```
score = (tag_matches * 0.5 + title_matches * 0.3 + content_matches * 0.1) / len(query_words)
score = min(score, 1.0)  # Cap at 1.0
```

**Return Format:**
```json
[
  {
    "id": "kb-002",
    "title": "Pending Charges Issue - Multiple Holds",
    "score": 0.8
  },
  {
    "id": "kb-001",
    "title": "Billing Overview - Understanding Your Charges",
    "score": 0.6
  }
]
```

**Mock Data Source:**
- File: `knowledge_base.json`
- 6 KB articles covering: billing, pending charges, 500 errors, dark mode, access, subscriptions
- Production: Replace with Elasticsearch, Algolia, or vector DB (Pinecone, Weaviate)

**Example Usage:**
```python
results = search_knowledge_base("pending charges billing")
# Returns KB articles about billing charges with relevance scores
```

---

## Tool 2: check_customer_history

### OpenAI Function Schema
```json
{
  "type": "function",
  "function": {
    "name": "check_customer_history",
    "description": "Retrieve customer account details including plan type (free/pro/enterprise), billing issues, open ticket count, and lifetime spend. Use this to understand customer tier and history.",
    "parameters": {
      "type": "object",
      "properties": {
        "customer_id": {
          "type": "string",
          "description": "The customer's unique identifier (e.g., 'cust_ent_123', 'cust_pro_007')"
        }
      },
      "required": ["customer_id"]
    }
  }
}
```

### Implementation Details

**Function Signature:**
```python
def check_customer_history(customer_id: str) -> Dict[str, Any]
```

**Data Model:**
```python
{
  "customer_id": str,          # Unique identifier
  "plan": str,                 # "free" | "pro" | "enterprise"
  "status": str,               # "active" | "suspended" | "cancelled"
  "billing_issues": List[str], # Known billing problems
  "open_tickets": int,         # Count of currently open tickets
  "lifetime_spend": float,     # Total revenue from customer
  "account_age_months": int,   # How long they've been a customer
  "seats": int                 # (Enterprise only) Number of seats
}
```

**Mock Database:**
```python
customers = {
  "cust_free_001": {
    "customer_id": "cust_free_001",
    "plan": "free",
    "billing_issues": ["multiple_pending_charges", "upgrade_failure"],
    "open_tickets": 1,
    "lifetime_spend": 0.0,
    "account_age_months": 4
  },
  "cust_ent_123": {
    "customer_id": "cust_ent_123",
    "plan": "enterprise",
    "billing_issues": [],
    "open_tickets": 1,
    "lifetime_spend": 50000.0,
    "account_age_months": 8,
    "seats": 45
  },
  "cust_pro_007": {
    "customer_id": "cust_pro_007",
    "plan": "pro",
    "billing_issues": [],
    "open_tickets": 1,
    "lifetime_spend": 5000.0,
    "account_age_months": 5
  }
}
```

**Fallback Handling:**
- Unknown customer_id returns default record with "unknown" plan
- Prevents tool errors when customer not found

**Production Integration:**
Replace with:
- Database query: `SELECT * FROM customers WHERE id = ?`
- CRM API call: Salesforce, HubSpot, Intercom
- Customer data warehouse query

**Example Usage:**
```python
history = check_customer_history("cust_ent_123")
# Returns: {"plan": "enterprise", "lifetime_spend": 50000.0, ...}
```

---

## Tool 3: check_system_status

### OpenAI Function Schema
```json
{
  "type": "function",
  "function": {
    "name": "check_system_status",
    "description": "Check the operational status of the platform in a specific geographic region. Returns status (operational/degraded/down), incident details, and affected services. Use this when investigating performance issues or errors.",
    "parameters": {
      "type": "object",
      "properties": {
        "region": {
          "type": "string",
          "description": "The geographic region to check (e.g., 'USA', 'Europe', 'Asia')"
        }
      },
      "required": ["region"]
    }
  }
}
```

### Implementation Details

**Function Signature:**
```python
def check_system_status(region: str) -> Dict[str, Any]
```

**Data Model:**
```python
{
  "region": str,                   # Geographic region
  "status": str,                   # "operational" | "degraded" | "down"
  "incident": str | None,          # Description of current incident
  "message": str,                  # Human-readable status message
  "affected_services": List[str],  # Services experiencing issues
  "estimated_recovery": str | None # ISO 8601 timestamp
}
```

**Mock Logic:**
```python
if region.lower() == "asia":
    return {
        "region": "Asia",
        "status": "degraded",
        "incident": "High latency and intermittent 500 errors detected",
        "affected_services": ["platform", "api"],
        "estimated_recovery": "2025-12-11T12:00:00Z"
    }
else:
    return {
        "region": region,
        "status": "operational",
        "incident": None,
        "affected_services": [],
        "estimated_recovery": None
    }
```

**Production Integration:**
Replace with:
- Status page API: Statuspage.io, Better Uptime
- Internal monitoring: Datadog, New Relic, Grafana
- Health check endpoints: `/health`, `/status` per region
- Real-time incident management system

**Example Usage:**
```python
status = check_system_status("Asia")
# Returns: {"status": "degraded", "incident": "High latency...", ...}
```

---

## Tool Registration in agent.py

All tools are registered in `tools.py`:

```python
# Tool function mapping for execution
TOOL_FUNCTIONS = {
    "search_knowledge_base": search_knowledge_base,
    "check_customer_history": check_customer_history,
    "check_system_status": check_system_status
}

# OpenAI function definitions
TOOL_DEFINITIONS = [
    # ... schemas above
]
```

**Function-Calling Flow:**

1. **Agent sends request to OpenAI** with `tools=TOOL_DEFINITIONS`
2. **Model decides which tools to call** based on ticket content
3. **Agent receives tool_calls** from API response
4. **Agent executes tools** via `TOOL_FUNCTIONS[tool_name](**args)`
5. **Agent sends tool results back** to OpenAI
6. **Model analyzes results** and returns final triage JSON

---

## Testing Tools Individually

Run `python tools.py` to test all tools without API calls:

```bash
=== Testing Tools ===

1. Search Knowledge Base:
   Query: 'pending charges billing'
   - kb-002: Pending Charges Issue (score: 0.8)
   - kb-001: Billing Overview (score: 0.6)

2. Check Customer History:
   Customer: cust_ent_123, Plan: enterprise, Issues: ['multiple_pending_charges', ...]

3. Check System Status - Asia:
   Region: Asia, Status: degraded
   Incident: High latency and intermittent 500 errors detected

4. Check System Status - Europe:
   Region: Europe, Status: operational
```

---

## Extending with New Tools

### Example: Add `check_feature_flags` tool

**1. Define the schema:**
```python
{
  "type": "function",
  "function": {
    "name": "check_feature_flags",
    "description": "Check which beta features are enabled for a customer",
    "parameters": {
      "type": "object",
      "properties": {
        "customer_id": {"type": "string", "description": "Customer ID"}
      },
      "required": ["customer_id"]
    }
  }
}
```

**2. Implement the function:**
```python
def check_feature_flags(customer_id: str) -> Dict[str, Any]:
    flags = {
        "cust_pro_007": {"dark_mode": True, "api_v2": False},
        "cust_ent_123": {"dark_mode": True, "api_v2": True, "sso": True}
    }
    return flags.get(customer_id, {})
```

**3. Register it:**
```python
TOOL_DEFINITIONS.append({...})
TOOL_FUNCTIONS["check_feature_flags"] = check_feature_flags
```

**4. Update system prompt** to instruct model when to use it

---

## Summary

| Tool | Purpose | Mock Data | Production Replacement |
|------|---------|-----------|----------------------|
| search_knowledge_base | Find existing solutions | JSON file (6 articles) | Elasticsearch, Vector DB |
| check_customer_history | Get customer context | Hardcoded dict (4 customers) | PostgreSQL, CRM API |
| check_system_status | Check infrastructure health | Hardcoded Asia=degraded | Statuspage API, Datadog |

All tools follow OpenAI function-calling schema standards and return structured JSON for reliable parsing.
