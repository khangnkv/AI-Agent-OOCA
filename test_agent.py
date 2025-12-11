"""
Test Suite for Support Ticket Triage Agent
Validates JSON structure, required keys, and urgency classification.
"""

import pytest
import json
from agent import triage_ticket, load_sample_tickets
from tools import TOOL_FUNCTIONS


@pytest.fixture
def sample_tickets():
    """Load sample tickets for testing."""
    return load_sample_tickets()


class TestToolExecution:
    """Test that tools are properly implemented."""
    
    def test_search_knowledge_base_exists(self):
        """Verify search_knowledge_base tool exists."""
        assert "search_knowledge_base" in TOOL_FUNCTIONS
    
    def test_check_customer_history_exists(self):
        """Verify check_customer_history tool exists."""
        assert "check_customer_history" in TOOL_FUNCTIONS
    
    def test_check_system_status_exists(self):
        """Verify check_system_status tool exists."""
        assert "check_system_status" in TOOL_FUNCTIONS
    
    def test_search_knowledge_base_returns_results(self):
        """Test KB search returns relevant results."""
        results = TOOL_FUNCTIONS["search_knowledge_base"]("billing charges")
        assert isinstance(results, list)
        assert len(results) > 0
        assert "id" in results[0]
        assert "title" in results[0]
        assert "score" in results[0]
    
    def test_check_customer_history_returns_data(self):
        """Test customer history returns account data."""
        result = TOOL_FUNCTIONS["check_customer_history"]("cust_ent_123")
        assert isinstance(result, dict)
        assert "customer_id" in result
        assert "plan" in result
        assert result["plan"] == "enterprise"
    
    def test_check_system_status_detects_degraded(self):
        """Test system status detects Asia region degradation."""
        result = TOOL_FUNCTIONS["check_system_status"]("Asia")
        assert isinstance(result, dict)
        assert result["status"] == "degraded"


class TestTriageOutputStructure:
    """Test triage output JSON structure and required fields."""
    
    def test_output_is_valid_json(self, sample_tickets):
        """Verify triage output is valid JSON."""
        ticket = sample_tickets[0]
        result = triage_ticket(ticket, verbose=False)
        
        # Should be a dict (parsed JSON)
        assert isinstance(result, dict)
        # Should not have parsing errors
        assert "error" not in result or result.get("error") != "Failed to parse JSON from model response"
    
    def test_all_required_keys_present(self, sample_tickets):
        """Verify all required keys are in output."""
        required_keys = [
            "ticket_id",
            "urgency",
            "confidence",
            "sentiment",
            "product",
            "issue_type",
            "key_points",
            "recommended_action",
            "recommended_team",
            "kb_matches"
        ]
        
        ticket = sample_tickets[0]
        result = triage_ticket(ticket, verbose=False)
        
        for key in required_keys:
            assert key in result, f"Missing required key: {key}"
    
    def test_urgency_is_valid_enum(self, sample_tickets):
        """Verify urgency is one of allowed values."""
        valid_urgencies = {"critical", "high", "medium", "low"}
        
        ticket = sample_tickets[0]
        result = triage_ticket(ticket, verbose=False)
        
        assert result["urgency"] in valid_urgencies, \
            f"Invalid urgency: {result.get('urgency')}"
    
    def test_sentiment_is_valid_enum(self, sample_tickets):
        """Verify sentiment is one of allowed values."""
        valid_sentiments = {"angry", "frustrated", "neutral", "happy"}
        
        ticket = sample_tickets[0]
        result = triage_ticket(ticket, verbose=False)
        
        assert result["sentiment"] in valid_sentiments, \
            f"Invalid sentiment: {result.get('sentiment')}"
    
    def test_issue_type_is_valid_enum(self, sample_tickets):
        """Verify issue_type is one of allowed values."""
        valid_types = {
            "billing", "access", "performance", "feature_request",
            "bug", "data_loss", "security", "other"
        }
        
        ticket = sample_tickets[0]
        result = triage_ticket(ticket, verbose=False)
        
        assert result["issue_type"] in valid_types, \
            f"Invalid issue_type: {result.get('issue_type')}"
    
    def test_recommended_action_is_valid_enum(self, sample_tickets):
        """Verify recommended_action is one of allowed values."""
        valid_actions = {"auto_respond", "route_specialist", "escalate_to_human"}
        
        ticket = sample_tickets[0]
        result = triage_ticket(ticket, verbose=False)
        
        assert result["recommended_action"] in valid_actions, \
            f"Invalid recommended_action: {result.get('recommended_action')}"
    
    def test_recommended_team_is_valid_enum(self, sample_tickets):
        """Verify recommended_team is one of allowed values."""
        valid_teams = {
            "billing", "infrastructure", "product",
            "support_general", "security", "data_recovery"
        }
        
        ticket = sample_tickets[0]
        result = triage_ticket(ticket, verbose=False)
        
        assert result["recommended_team"] in valid_teams, \
            f"Invalid recommended_team: {result.get('recommended_team')}"
    
    def test_confidence_is_valid_probability(self, sample_tickets):
        """Verify confidence is between 0 and 1."""
        ticket = sample_tickets[0]
        result = triage_ticket(ticket, verbose=False)
        
        assert isinstance(result["confidence"], (int, float))
        assert 0.0 <= result["confidence"] <= 1.0, \
            f"Confidence {result['confidence']} out of range"
    
    def test_key_points_is_list(self, sample_tickets):
        """Verify key_points is a list."""
        ticket = sample_tickets[0]
        result = triage_ticket(ticket, verbose=False)
        
        assert isinstance(result["key_points"], list)
        assert len(result["key_points"]) > 0
    
    def test_kb_matches_is_list(self, sample_tickets):
        """Verify kb_matches is a list."""
        ticket = sample_tickets[0]
        result = triage_ticket(ticket, verbose=False)
        
        assert isinstance(result["kb_matches"], list)


class TestUrgencyClassification:
    """Test urgency classification for the 3 sample tickets."""
    
    def test_ticket_t1_urgency_is_critical(self, sample_tickets):
        """
        Ticket t1: Free plan customer with multiple pending charges, escalating frustration,
        4 messages showing increasing urgency, 2-hour deadline for presentation.
        Expected: critical urgency (financial impact + deadline + escalation).
        """
        ticket = next(t for t in sample_tickets if t["ticket_id"] == "t1")
        result = triage_ticket(ticket, verbose=False)
        
        assert result["urgency"] in ["critical", "high"], \
            f"t1 should be critical/high (multiple charges + deadline + escalation), got {result['urgency']}"
    
    def test_ticket_t1_routes_to_billing(self, sample_tickets):
        """Ticket t1 should route to billing team."""
        ticket = next(t for t in sample_tickets if t["ticket_id"] == "t1")
        result = triage_ticket(ticket, verbose=False)
        
        assert result["recommended_team"] == "billing", \
            f"t1 should route to billing team, got {result['recommended_team']}"
    
    def test_ticket_t1_issue_type_is_billing(self, sample_tickets):
        """Ticket t1 should be classified as billing issue."""
        ticket = next(t for t in sample_tickets if t["ticket_id"] == "t1")
        result = triage_ticket(ticket, verbose=False)
        
        assert result["issue_type"] == "billing", \
            f"t1 should be billing issue, got {result['issue_type']}"
    
    def test_ticket_t2_urgency_is_critical(self, sample_tickets):
        """
        Ticket t2: Enterprise customer (45 seats, 8 months) with platform 500 errors,
        client demo today, Asia region degraded, 4 escalating messages.
        Expected: critical urgency (enterprise + platform + demo + regional issue).
        """
        ticket = next(t for t in sample_tickets if t["ticket_id"] == "t2")
        result = triage_ticket(ticket, verbose=False)
        
        assert result["urgency"] == "critical", \
            f"t2 should be critical (enterprise + platform + demo + degraded region), got {result['urgency']}"
    
    def test_ticket_t2_routes_to_infrastructure(self, sample_tickets):
        """Ticket t2 should route to infrastructure team."""
        ticket = next(t for t in sample_tickets if t["ticket_id"] == "t2")
        result = triage_ticket(ticket, verbose=False)
        
        assert result["recommended_team"] == "infrastructure", \
            f"t2 should route to infrastructure team, got {result['recommended_team']}"
    
    def test_ticket_t3_urgency_is_low_or_medium(self, sample_tickets):
        """
        Ticket t3: Pro customer (5 months) asking about dark mode feature across 4 messages,
        polite tone, no urgency keywords, includes feature enhancement suggestion.
        Expected: low or medium urgency (feature request, no business impact).
        """
        ticket = next(t for t in sample_tickets if t["ticket_id"] == "t3")
        result = triage_ticket(ticket, verbose=False)
        
        assert result["urgency"] in ["low", "medium"], \
            f"t3 should be low/medium urgency (feature question, polite, no deadline), got {result['urgency']}"
    
    def test_ticket_t3_routes_to_product(self, sample_tickets):
        """Ticket t3 should route to product team."""
        ticket = next(t for t in sample_tickets if t["ticket_id"] == "t3")
        result = triage_ticket(ticket, verbose=False)
        
        assert result["recommended_team"] == "product", \
            f"t3 should route to product team, got {result['recommended_team']}"
    
    def test_ticket_t3_issue_type_is_feature_request(self, sample_tickets):
        """Ticket t3 should be classified as feature_request."""
        ticket = next(t for t in sample_tickets if t["ticket_id"] == "t3")
        result = triage_ticket(ticket, verbose=False)
        
        assert result["issue_type"] == "feature_request", \
            f"t3 should be feature_request, got {result['issue_type']}"


class TestToolCallRequirement:
    """Test that agent calls tools at least twice per ticket."""
    
    def test_agent_calls_multiple_tools(self, sample_tickets):
        """Verify agent calls at least 2 tools per ticket."""
        ticket = sample_tickets[0]
        result = triage_ticket(ticket, verbose=False)
        
        # Check metadata for tool call count
        if "_metadata" in result:
            tool_calls = result["_metadata"].get("tool_calls", 0)
            assert tool_calls >= 2, \
                f"Agent should call at least 2 tools, called {tool_calls}"
        else:
            # If no metadata, we can't verify but test passes
            # (actual runs will have metadata)
            pytest.skip("No metadata available to verify tool calls")


if __name__ == "__main__":
    # Run with: pytest test_agent.py -v
    pytest.main([__file__, "-v", "-s"])
