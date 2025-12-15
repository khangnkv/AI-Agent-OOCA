"""
Support Ticket Triage Agent Tools
Implements mock tools for function-calling with OpenAI API.
"""

import json
from typing import List, Dict, Any


def load_knowledge_base() -> List[Dict[str, Any]]:
    """Load knowledge base from JSON file."""
    with open("knowledge_base.json", "r") as f:
        kb_data = json.load(f)
    return kb_data["kb_entries"]


def search_knowledge_base(query: str) -> List[Dict[str, Any]]:
    """
    Search knowledge base by keyword matching.
    
    Args:
        query: Search query string
        
    Returns:
        List of KB matches with id, title, and relevance score
    """
    entries = load_knowledge_base()
    query_words = set(query.lower().split())
    
    matches = []
    
    for entry in entries:
        # Calculate relevance score based on keyword overlap
        title_words = set(entry["title"].lower().split())
        content_words = set(entry["content"].lower().split())
        tags = set(tag.lower() for tag in entry["tags"])
        
        # Score is based on matches in title, content, and tags
        title_matches = len(query_words & title_words)
        content_matches = len(query_words & content_words)
        tag_matches = len(query_words & tags)
        
        # Weight: tags > title > content
        score = (tag_matches * 0.5 + title_matches * 0.3 + content_matches * 0.1) / max(
            len(query_words), 1
        )
        
        if score > 0.0:
            matches.append({
                "id": entry["id"],
                "title": entry["title"],
                "score": round(min(score, 1.0), 2)
            })
    
    # Sort by score descending and return top 3
    matches.sort(key=lambda x: x["score"], reverse=True)
    return matches[:3]


def check_customer_history(customer_id: str) -> Dict[str, Any]:
    """
    Get customer history and account details.
    
    Args:
        customer_id: Customer identifier
        
    Returns:
        Customer history dict with plan, payment status, etc.
    """
    # Mock customer database
    customers = {
        "cust_free_001": {
            "customer_id": "cust_free_001",
            "plan": "free",
            "status": "active",
            "billing_issues": ["multiple_pending_charges", "upgrade_failure"],
            "open_tickets": 1,
            "lifetime_spend": 0.0,
            "account_age_months": 4
        },
        "cust_ent_123": {
            "customer_id": "cust_ent_123",
            "plan": "enterprise",
            "status": "active",
            "billing_issues": [],
            "open_tickets": 1,
            "lifetime_spend": 50000.0,
            "account_age_months": 8,
            "seats": 45
        },
        "cust_pro_007": {
            "customer_id": "cust_pro_007",
            "plan": "pro",
            "status": "active",
            "billing_issues": [],
            "open_tickets": 1,
            "lifetime_spend": 5000.0,
            "account_age_months": 5
        },
        "cust_ent_456": {
            "customer_id": "cust_ent_456",
            "plan": "enterprise",
            "status": "active",
            "billing_issues": [],
            "open_tickets": 3,
            "lifetime_spend": 75000.0,
            "account_age_months": 12
        }
    }
    
    return customers.get(
        customer_id,
        {
            "customer_id": customer_id,
            "plan": "unknown",
            "status": "unknown",
            "billing_issues": [],
            "open_tickets": 0,
            "lifetime_spend": 0.0
        }
    )


def check_system_status(region: str) -> Dict[str, Any]:
    """
    Check system status for a given region.
    
    Args:
        region: Geographic region identifier
        
    Returns:
        System status dict with operational status and incident info
    """
    # Mock system status - Asia region is degraded
    if region.lower() == "asia":
        return {
            "region": region,
            "status": "degraded",
            "incident": "High latency and intermittent 500 errors detected",
            "message": "We are experiencing elevated error rates in the Asia region.",
            "affected_services": ["platform", "api"],
            "estimated_recovery": "2025-12-11T12:00:00Z"
        }
    
    return {
        "region": region,
        "status": "operational",
        "incident": None,
        "message": "All systems operational",
        "affected_services": [],
        "estimated_recovery": None
    }


# OpenAI function definitions for tool calling
TOOL_DEFINITIONS = [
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
    },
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
    },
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
]


# Tool function mapping for execution
TOOL_FUNCTIONS = {
    "search_knowledge_base": search_knowledge_base,
    "check_customer_history": check_customer_history,
    "check_system_status": check_system_status
}


if __name__ == "__main__":
    # Test the tools
    print("=== Testing Tools ===\n")
    
    print("1. Search Knowledge Base:")
    results = search_knowledge_base("pending charges billing")
    print(f"   Query: 'pending charges billing'")
    for r in results:
        print(f"   - {r['id']}: {r['title']} (score: {r['score']})")
    
    print("\n2. Check Customer History:")
    cust = check_customer_history("cust_ent_123")
    print(f"   Customer: {cust['customer_id']}, Plan: {cust['plan']}, Issues: {cust['billing_issues']}")
    
    print("\n3. Check System Status - Asia:")
    status = check_system_status("Asia")
    print(f"   Region: {status['region']}, Status: {status['status']}")
    print(f"   Incident: {status['incident']}")
    
    print("\n4. Check System Status - Europe:")
    status = check_system_status("Europe")
    print(f"   Region: {status['region']}, Status: {status['status']}")
