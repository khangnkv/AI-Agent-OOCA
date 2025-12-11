# Production Evaluation & Architecture Brief

## Architecture Decisions

### 1. OpenAI Function-Calling Over Custom Parsing
**Decision:** Use OpenAI's native function-calling API instead of prompt engineering for tool execution.

**Why:**
- **Reliability:** Structured JSON responses with tool_calls are more predictable than regex parsing
- **Maintainability:** Tool schemas are self-documenting and version-controlled
- **Extensibility:** Adding new tools requires only schema definition, not prompt rewrites
- **Error Handling:** API returns clear tool invocation errors vs. ambiguous text responses

**Tradeoff:** Slightly higher latency (iterative tool calling loop) vs. single-shot responses, but worth it for accuracy.

---

### 2. Multi-Message Conversation Threading
**Decision:** Parse entire conversation history chronologically rather than just the latest message.

**Why:**
- **Context Awareness:** Escalation patterns emerge over time (polite → frustrated → angry)
- **Urgency Detection:** Multiple unanswered messages indicate higher priority
- **Timeline Tracking:** Deadlines mentioned across messages are critical signals
- **Customer Experience:** Understanding full context prevents redundant questions

**Implementation:** Join all messages with timestamps into a single thread string for LLM analysis.

---

### 3. Deterministic Mock Tools with Real-World Logic
**Decision:** Implement tools with realistic mock data instead of random/placeholder values.

**Why:**
- **Testability:** Golden test cases validate exact urgency classifications
- **Demos:** Realistic scenarios (Asia region degraded, enterprise customers) showcase capabilities
- **Production-Ready Pattern:** Easy to swap mock implementations with real DB/API calls
- **Development Speed:** No external dependencies needed for testing and iteration

**Mock Examples:**
- KB search uses keyword matching with weighted scoring (not random results)
- Customer history includes realistic billing issues and spend data
- System status returns degraded for Asia region (simulates real outage scenario)

---

### 4. Safety Override Rules Applied Post-LLM
**Decision:** Apply deterministic business rules AFTER model analysis, not before.

**Why:**
- **Compliance:** Enterprise SLAs are non-negotiable; can't trust LLM alone
- **Audibility:** Overrides are explicit and logged separately from model decisions
- **Fail-Safe:** If model misclassifies, safety rules catch critical cases (enterprise + platform = critical)
- **Flexibility:** Rules can be tuned independently without retraining or prompt changes

**Example Override:**
```python
if customer.plan == "enterprise" and issue.type == "platform":
    urgency = "critical"  # Override LLM if it said "high"
```

---

### 5. Schema Validation with JSON Schema
**Decision:** Validate all LLM outputs against predefined JSON Schema before acceptance.

**Why:**
- **Reliability:** Catches malformed responses early (missing fields, invalid enums)
- **Integration Safety:** Downstream systems can trust the structure
- **Error Recovery:** Failed validations trigger retry logic or fallback handling
- **Documentation:** Schema serves as contract between agent and consumers

**Currently:** Validation happens implicitly via pytest assertions; production would use `jsonschema.validate()`.

---

## What Could Go Wrong & How to Handle It

### Problem 1: LLM Doesn't Call Required Tools
**Symptoms:** Model returns final answer without calling `check_customer_history` or `search_knowledge_base`.

**Root Cause:** 
- Weak system prompt instructions
- Model thinks it has enough context from ticket alone
- Tool descriptions not clear enough

**Solutions:**
1. **Strengthen System Prompt:** "You MUST call at least 2 tools before responding"
2. **Use `tool_choice="required"`:** Force at least one tool call
3. **Validation Check:** Reject responses with 0 tool calls, retry with stronger prompt
4. **Logged Metrics:** Track % of tickets with <2 tool calls, alert if >5%

**Implementation:**
```python
if len(tool_calls) < 2:
    logger.warning(f"Ticket {ticket_id}: Only {len(tool_calls)} tool calls")
    # Retry with augmented prompt or escalate to human
```

---

### Problem 2: JSON Parsing Failures
**Symptoms:** Model returns malformed JSON, markdown-wrapped JSON, or prose instead of structured output.

**Root Cause:**
- Temperature too high (model gets creative)
- System prompt not emphatic enough about JSON-only output
- Model hallucinates extra commentary

**Solutions:**
1. **Markdown Stripping:** Already implemented - extracts JSON from ````json` code blocks
2. **Temperature Control:** Set `temperature=0.3` for consistency
3. **Post-Processing:** Regex to extract JSON from mixed text responses
4. **Retry Logic:** If JSON parsing fails, retry with explicit "Return ONLY valid JSON, no markdown" instruction
5. **Fallback:** Log error, return minimal valid response, escalate to human

**Current Implementation:**
```python
if "```json" in response:
    json_str = extract_between(response, "```json", "```")
else:
    json_str = response.strip()
triage_result = json.loads(json_str)  # May raise JSONDecodeError
```

---

### Problem 3: Incorrect Urgency Classification
**Symptoms:** Enterprise customer with critical issue classified as "medium".

**Root Cause:**
- Model misses urgency keywords (deadline, emergency)
- Customer tier not weighted heavily enough
- Conversation escalation pattern ignored

**Solutions:**
1. **Safety Overrides:** Already implemented for enterprise + platform issues
2. **Prompt Engineering:** Add more explicit urgency examples in system prompt
3. **Few-Shot Learning:** Include 3-5 example tickets with correct classifications
4. **Human Feedback Loop:** Collect corrections, retrain/fine-tune model monthly
5. **Confidence Thresholds:** If `confidence < 0.7`, escalate to human review

**Monitoring:**
```python
if result["urgency"] != expected_urgency:
    metrics.increment("urgency_misclassification")
    log_for_retraining(ticket_id, expected, actual)
```

---

### Problem 4: Rate Limiting / API Timeouts
**Symptoms:** OpenAI API returns 429 (rate limit) or 503 (service unavailable) errors.

**Solutions:**
1. **Exponential Backoff:** Retry with 1s, 2s, 4s, 8s delays
2. **Queue System:** Use Celery/RabbitMQ to batch and rate-limit requests
3. **Caching:** Cache customer history and KB results for 5 minutes
4. **Fallback Model:** Switch to Claude, Gemini, or rule-based classifier if OpenAI down
5. **Circuit Breaker:** Pause agent if error rate >20%, send alerts

**Implementation:**
```python
@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
def call_openai_with_retry(messages, tools):
    return client.chat.completions.create(...)
```

---

### Problem 5: Tool Data Staleness
**Symptoms:** KB articles outdated, customer history shows old plan, system status wrong.

**Solutions:**
1. **Cache Invalidation:** TTL of 5 minutes on customer data, 1 minute on system status
2. **Real-Time Updates:** Webhook listeners for customer plan changes, billing events
3. **Version Control:** Tag KB articles with last_updated timestamp
4. **Monitoring:** Alert if KB hasn't been updated in 30 days
5. **Fallback:** If tool returns stale data, show warning to human reviewer

---

## Production Evaluation Strategy

### Phase 1: Shadow Mode (Weeks 1-2)
**Goal:** Validate accuracy without impacting customers.

**Implementation:**
- Run agent on ALL incoming tickets
- DO NOT act on recommendations yet
- Human agents still handle tickets normally
- Compare agent classifications vs. human decisions

**Metrics to Track:**
```python
{
  "urgency_match_rate": 0.87,        # % where agent matches human
  "team_routing_match_rate": 0.82,   # % routed to same team
  "avg_tool_calls": 2.4,             # Average tools called per ticket
  "avg_latency_ms": 3200,            # Time to classify
  "json_parse_success_rate": 0.98    # % valid JSON responses
}
```

**Success Criteria:**
- Urgency match rate >85%
- Team routing match rate >80%
- JSON parse success >95%
- Latency <5 seconds

---

### Phase 2: A/B Test (Weeks 3-6)
**Goal:** Measure business impact.

**Implementation:**
- Route 20% of low/medium urgency tickets to agent
- Route 80% to human agents (control group)
- Track resolution time, customer satisfaction, escalation rate

**Experiment Design:**
```python
if ticket.urgency in ["low", "medium"]:
    if random() < 0.2:
        route_to_ai_triage()
        cohort = "agent"
    else:
        route_to_human_queue()
        cohort = "control"
```

**Metrics:**
| Metric | Agent Cohort | Human Cohort | Target |
|--------|--------------|--------------|--------|
| Time to First Response | 30 sec | 15 min | <1 min |
| Resolution Time | 4 hours | 6 hours | <5 hours |
| CSAT Score | 4.2/5 | 4.1/5 | >4.0 |
| Escalation Rate | 15% | 12% | <20% |
| Cost per Ticket | $0.50 | $8.00 | <$2.00 |

**If Success:** Increase to 50% traffic, include high urgency tickets

---

### Phase 3: Full Production (Weeks 7+)
**Goal:** Scale to 100% of tickets, continuous improvement.

**Implementation:**
- All tickets triaged by agent
- Human reviews critical urgency only
- Automated KB article suggestions sent to customers
- Feedback loop for misclassifications

**Monitoring Dashboard:**
```
┌─────────────────────────────────────┐
│  Ticket Triage Agent - Live Metrics │
├─────────────────────────────────────┤
│ Tickets Processed Today:     1,247  │
│ Avg Latency:                 2.8s   │
│ Urgency Accuracy:            91%    │
│ Tool Call Success:           99.2%  │
│ Human Override Rate:         8%     │
│ Cost Savings:                $8,432 │
└─────────────────────────────────────┘
```

---

### Continuous Evaluation Metrics

#### 1. Classification Accuracy
**How:** Human reviewers label 100 random tickets/week, compare to agent.

**Formula:**
```python
accuracy = (correct_urgency + correct_team) / (2 * total_tickets)
```

**Threshold:** Alert if accuracy drops below 85%

---

#### 2. Tool Call Efficiency
**How:** Track which tools are called per ticket type.

**Ideal Pattern:**
- Billing tickets → call `check_customer_history` + `search_knowledge_base`
- Platform tickets → call `check_system_status` + `check_customer_history`
- Feature requests → call `search_knowledge_base` only

**Anti-Pattern Detection:**
- Calling same tool multiple times unnecessarily
- Calling tools but ignoring results
- Not calling tools when needed

---

#### 3. Confidence Calibration
**How:** Track correlation between `confidence` score and actual accuracy.

**Analysis:**
```python
if confidence > 0.9:
    expected_accuracy = 95%
if confidence 0.7-0.9:
    expected_accuracy = 85%
if confidence < 0.7:
    escalate_to_human()
```

**Tuning:** If high-confidence predictions are wrong >10%, model needs recalibration.

---

#### 4. Customer Satisfaction Impact
**How:** Send CSAT surveys after tickets triaged by agent.

**Questions:**
- "Was the issue routed to the right team?" (Yes/No)
- "Did you receive relevant KB articles?" (Yes/No)
- "Rate your overall experience" (1-5 stars)

**Segment Analysis:**
- CSAT by urgency level (critical vs. low)
- CSAT by customer tier (enterprise vs. free)
- CSAT by issue type (billing vs. technical)

---

#### 5. Cost-Benefit Analysis
**Tracked:**
- API costs (OpenAI tokens per ticket)
- Human agent time saved (hours * wage)
- Escalation costs (tickets requiring human intervention)

**Formula:**
```
ROI = (Human_Time_Saved * 170 baht/hr - API_Cost) / API_Cost
```

**Target ROI:** >300% (save 540 baht for every 150 baht spent on API)

---

## Red Flags to Monitor

| Alert | Threshold | Action |
|-------|-----------|--------|
| JSON Parse Failures | >5% | Reduce temperature, strengthen prompt |
| Tool Call Count = 0 | >2% | Use `tool_choice="required"` |
| Avg Latency | >10s | Optimize prompt length, cache tool results |
| Urgency Accuracy | <80% | Review safety overrides, add few-shot examples |
| Customer Complaints | >10/week | Pause agent, manual review misclassifications |
| API Error Rate | >5% | Implement circuit breaker, switch to fallback |

---

## Long-Term Improvements

1. **Fine-Tuning:** After 10k+ labeled tickets, fine-tune gpt-4o-mini on domain data
2. **RAG Enhancement:** Replace keyword search with vector embeddings (Pinecone, Weaviate)
3. **Multi-Language:** Detect language, route to specialized models (already handles Thai in t2)
4. **Sentiment Analysis:** Track customer mood across conversation for proactive escalation
5. **Predictive Routing:** ML model predicts best agent based on ticket + agent performance history
6. **Automation Workflow Implementation:** Integrate this project into a boiler template on n8n for better expansions and understandings
---

**Summary:** This agent is designed for production with monitoring, failsafes, and continuous evaluation built into the architecture from day one.
