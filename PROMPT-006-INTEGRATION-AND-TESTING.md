# PROMPT-006: End-to-End Integration & Testing
## Goal 6 — Assemble All Components into Working Diagnostic Agent and Validate on Real Scenarios

**Status:** Ready for specification  
**Estimated Duration:** 3-4 hours  
**Dependencies:** Goals 1-5 (all prior data and logic)  
**Deliverables:** 3 files (see Expected Outcomes)

---

## Context

You're assembling a **complete interactive diagnostic agent** that:

1. **Takes operator input** (natural language description of problem)
2. **Ranks candidate errors** (Goal 4: ErrorRanker)
3. **Guides evidence gathering** (Goal 5: Evidence sequences)
4. **Confirms root cause** (Goal 3: Hypothesis phase)
5. **Provides step-by-step resolution** (Goal 3: Resolution phase)
6. **Works with a local small LLM** (GPT-2, Llama, Mistral, etc.)

**Architecture Overview:**

```
Operator Input
    ↓
[Phase 1: Greeting] ← Dialogue Template
    ↓
[Phase 2: Observation] ← Dialogue Template
    ↓
[ErrorRanker] ← Goal 4: Identifies candidate errors
    ↓
[Phase 3: Evidence Gathering] ← Dialogue Template + Evidence Requirements (Goal 5)
    ↓
[Evidence Validation] ← Goal 5: Decision rules
    ↓
[Phase 4: Hypothesis Confirmation] ← Dialogue Template
    ↓
[Phase 5: Guided Resolution] ← Dialogue Template + Resolution Steps
    ↓
Operator Confirms Fix Works
    ↓
[Dialogue Complete]
```

**Key Design Goal:**

The LLM acts as the **dialogue engine**, but is constrained by **structured prompts and logic**. The agent provides:
- What to ask (from dialogue templates)
- When to ask it (from evidence sequences)
- How to interpret answers (from evidence validation)
- What to tell operator (from resolution steps)

This enables a small LLM to perform reliably without hallucination.

---

## Task Definition

### 1. Design the Agent Orchestrator

Create the main `DiagnosticAgent` class that coordinates all components.

**Class Structure:**

```python
class DiagnosticAgent:
    """
    Orchestrates diagnostic dialogue using:
    - ErrorRanker (Goal 4)
    - Dialogue Templates (Goal 3)
    - Evidence Requirements (Goal 5)
    - LLM (GPT-2 or similar, external)
    """
    
    def __init__(self, 
                 error_jsonl_path,
                 evidence_json_path,
                 dialogue_templates_path,
                 llm_model_path):
        """Initialize agent with all knowledge bases."""
        self.ranker = ErrorRanker(error_jsonl_path)
        self.errors = load_jsonl(error_jsonl_path)
        self.evidence_reqs = load_json(evidence_json_path)
        self.dialogue_templates = load_markdown(dialogue_templates_path)
        self.llm = load_llm_model(llm_model_path)
        self.conversation_state = ConversationState()
    
    def start_conversation(self):
        """Begin diagnostic conversation (Phase 1: Greeting)."""
        greeting_prompt = self.get_phase_prompt(phase=1)
        agent_opening = self.llm.generate(greeting_prompt)
        return agent_opening
    
    def process_operator_input(self, operator_text: str) -> dict:
        """
        Main loop: Process operator input and return agent response.
        
        Returns:
            {
                "agent_response": str,
                "current_phase": int,
                "conversation_state": dict,
                "error_candidates": [RankingResult],
                "next_action": str  # "gather_evidence", "confirm_hypothesis", etc.
            }
        """
        # Update state with operator input
        self.conversation_state.add_operator_input(operator_text)
        
        # If in early phases, use ranking
        if self.conversation_state.phase == 2:
            candidates = self.ranker.rank_errors(operator_text, top_k=3)
            self.conversation_state.error_candidates = candidates
        
        # Determine what to ask next
        next_action = self._decide_next_action()
        
        # Generate agent response using dialogue templates + LLM
        agent_response = self._generate_response(next_action)
        
        # Check if diagnostic is complete
        if self._is_diagnosis_complete():
            return self._generate_resolution_guidance()
        
        # Return state for next turn
        return {
            "agent_response": agent_response,
            "current_phase": self.conversation_state.phase,
            "error_candidates": self.conversation_state.error_candidates,
            "next_action": next_action,
            "evidence_collected": self.conversation_state.evidence_collected
        }
    
    def _decide_next_action(self) -> str:
        """
        Decide what phase to move to next.
        
        Returns: "observe", "gather_evidence", "confirm", "resolve", "complete"
        """
        current_phase = self.conversation_state.phase
        
        if current_phase == 1:  # Greeting → Observation
            return "observe"
        
        elif current_phase == 2:  # Observation → Ranking
            candidates = self.ranker.rank_errors(
                self.conversation_state.latest_input, 
                top_k=1
            )
            if candidates[0].confidence > 0.80:
                return "gather_evidence"
            else:
                return "clarify_observation"  # Ask more about symptoms
        
        elif current_phase == 3:  # Evidence Gathering
            confidence = self._evaluate_diagnosis_confidence()
            if confidence >= 0.85:
                return "confirm"  # Move to Phase 4
            else:
                return "gather_more_evidence"
        
        elif current_phase == 4:  # Hypothesis Confirmation
            return "resolve"  # Move to Phase 5
        
        elif current_phase == 5:  # Resolution
            if self._operator_confirms_fix():
                return "complete"
            else:
                return "troubleshoot_resolution"
    
    def _generate_response(self, next_action: str) -> str:
        """
        Generate agent response using LLM + templates.
        
        Strategy:
        1. Get dialogue template for current phase
        2. Create context-aware prompt for LLM
        3. Constraint: LLM must stay within template boundaries
        4. Return response to operator
        """
        
        # Get relevant template
        phase_template = self.get_phase_prompt(phase=self.conversation_state.phase)
        
        # Build context for LLM
        context = self._build_llm_context(next_action)
        
        # Construct constrained prompt
        llm_prompt = self._create_constrained_prompt(
            phase_template,
            context,
            next_action
        )
        
        # Generate response
        response = self.llm.generate(
            prompt=llm_prompt,
            max_tokens=150,  # Keep responses concise
            temperature=0.3  # Low temperature = more deterministic
        )
        
        return response
    
    def _build_llm_context(self, next_action: str) -> dict:
        """Build context dictionary for LLM prompt."""
        context = {
            "current_phase": self.conversation_state.phase,
            "phase_name": PHASE_NAMES[self.conversation_state.phase],
            "error_candidates": self.conversation_state.error_candidates,
            "evidence_so_far": self.conversation_state.evidence_collected,
            "operator_last_input": self.conversation_state.latest_input,
            "next_action": next_action,
            "conversation_turn": self.conversation_state.turn_count
        }
        return context
    
    def _create_constrained_prompt(self, template, context, action) -> str:
        """
        Create a prompt that constrains LLM behavior.
        
        Example:
        ```
        You are a diagnostic assistant for factory equipment.
        The operator just reported a problem with CP-AM-MAG.
        
        Current Phase: Phase 3 - Evidence Gathering
        Error Candidates: "No pallet present" (95% confidence)
        
        Your task: Ask about the BG7 sensor status.
        
        You must ask ONE specific question:
        - "Can you check the CP-AM-MAG I/O module and look for the LED labeled 'BG7'. Is it ON or OFF?"
        
        Do not ask multiple questions.
        Do not make assumptions about sensor status.
        Keep your response to one sentence.
        ```
        """
        
        # Build prompt from template + context
        prompt = f"""You are a diagnostic assistant for factory equipment maintenance.

Current Situation:
- Equipment: {context.get('error_candidates', [{}])[0].get('system', 'CP-AM-MAG')}
- Error Candidate: {context.get('error_candidates', [{}])[0].get('error_name', 'Unknown')}
- Phase: {context['phase_name']}
- Turn: {context['conversation_turn']}/5

Operator's last input: "{context['operator_last_input']}"

Task: {action}

{template}

Remember:
1. Keep questions specific and actionable
2. Ask ONE thing at a time
3. Use simple language
4. Don't make assumptions
5. Stay professional and calm

Your response:"""
        
        return prompt
    
    def _evaluate_diagnosis_confidence(self) -> float:
        """
        Evaluate confidence in diagnosis based on evidence collected.
        
        Uses evidence validation rules from Goal 5.
        Returns: confidence score 0-1
        """
        error_candidate = self.conversation_state.error_candidates[0]
        evidence_reqs = self.evidence_reqs[error_candidate.error_id]
        
        # Check which mandatory evidence has been collected
        mandatory_items = evidence_reqs["evidence_sufficiency"]["minimum_mandatory"]
        collected = self.conversation_state.evidence_collected
        
        items_collected = len([e for e in mandatory_items if e in collected])
        confidence = items_collected / len(mandatory_items)
        
        return confidence
    
    def _is_diagnosis_complete(self) -> bool:
        """Check if we have enough info to provide resolution."""
        confidence = self._evaluate_diagnosis_confidence()
        return confidence >= 0.85
    
    def _generate_resolution_guidance(self) -> dict:
        """
        Generate step-by-step resolution for confirmed root cause.
        
        Returns structured resolution with steps and verification checks.
        """
        error = self.conversation_state.error_candidates[0]
        resolution_steps = self.errors[error.error_id]["resolution"]["steps"]
        
        return {
            "agent_response": self._format_resolution(resolution_steps),
            "current_phase": 5,
            "status": "ready_for_resolution",
            "root_cause": error.error_name,
            "confidence": self._evaluate_diagnosis_confidence()
        }
    
    def _format_resolution(self, steps: list) -> str:
        """Format resolution steps for operator."""
        formatted = "Here's how to fix this:\n\n"
        for i, step in enumerate(steps, 1):
            formatted += f"{i}. {step}\n"
        formatted += "\nLet me know when you've completed these steps."
        return formatted
    
    def _operator_confirms_fix(self) -> bool:
        """Check if operator confirms the fix worked."""
        latest_input = self.conversation_state.latest_input.lower()
        confirmation_keywords = ["working", "fixed", "solved", "done", "yes", "confirmed"]
        return any(kw in latest_input for kw in confirmation_keywords)
    
    def get_conversation_summary(self) -> dict:
        """Return summary of dialogue for testing/debugging."""
        return {
            "total_turns": self.conversation_state.turn_count,
            "error_identified": self.conversation_state.error_candidates[0].error_name if self.conversation_state.error_candidates else None,
            "confidence": self._evaluate_diagnosis_confidence(),
            "evidence_collected": self.conversation_state.evidence_collected,
            "phases_traversed": self.conversation_state.phases_visited,
            "full_transcript": self.conversation_state.transcript
        }
```

---

### 2. Define Conversation State Management

Track dialogue state across turns.

**ConversationState Class:**

```python
@dataclass
class ConversationState:
    """Tracks state throughout diagnostic conversation."""
    
    phase: int = 1  # Current dialogue phase (1-5)
    turn_count: int = 0
    
    # What we know
    error_candidates: List[RankingResult] = field(default_factory=list)
    evidence_collected: Dict[str, Any] = field(default_factory=dict)
    operator_inputs: List[str] = field(default_factory=list)
    agent_responses: List[str] = field(default_factory=list)
    
    # For navigation
    phases_visited: List[int] = field(default_factory=list)
    latest_input: str = ""
    
    # Metadata
    timestamp_start: datetime = field(default_factory=datetime.now)
    conversation_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    def add_operator_input(self, text: str) -> None:
        """Record operator input."""
        self.operator_inputs.append(text)
        self.latest_input = text
        self.turn_count += 1
    
    def add_agent_response(self, text: str) -> None:
        """Record agent response."""
        self.agent_responses.append(text)
    
    def set_phase(self, phase: int) -> None:
        """Move to next phase."""
        if phase not in self.phases_visited:
            self.phases_visited.append(phase)
        self.phase = phase
    
    def record_evidence(self, evidence_id: str, finding: Any) -> None:
        """Record a piece of evidence."""
        self.evidence_collected[evidence_id] = finding
    
    @property
    def transcript(self) -> List[tuple]:
        """Return full conversation transcript."""
        turns = []
        for op_input, agent_resp in zip(self.operator_inputs, self.agent_responses):
            turns.append(("operator", op_input))
            turns.append(("agent", agent_resp))
        return turns
    
    def duration_minutes(self) -> float:
        """Return conversation duration in minutes."""
        elapsed = datetime.now() - self.timestamp_start
        return elapsed.total_seconds() / 60
```

---

### 3. Create Test Scenarios and Evaluation Framework

Build realistic test cases simulating operator interactions.

**Test Scenario Structure:**

```python
@dataclass
class TestScenario:
    """A simulated operator interaction scenario."""
    
    scenario_id: str
    scenario_name: str
    expected_error: str  # Which error should be diagnosed?
    expected_root_cause: str
    
    operator_inputs: List[str]
    # Example:
    # [
    #   "The conveyor stopped and the HMI says 'No pallet present! Check pallet/sensor BG7.'",
    #   "BG7 LED is OFF",
    #   "No, the carrier is empty.",
    #   "Okay, I'll load one now. (pause) Done. It's working again!"
    # ]
    
    expected_metrics: dict
    # Example:
    # {
    #   "dialogue_turns": 4,
    #   "root_cause_accuracy": True,
    #   "confidence": 0.95,
    #   "time_minutes": 2.5
    # }


# Test Scenarios - 3 errors × 2-3 scenarios each

SCENARIOS = [
    # Error 1: No Pallet Present
    TestScenario(
        scenario_id="SCENARIO-001-A",
        scenario_name="No Pallet - Missing Pallet (Clear Case)",
        expected_error="CP-AM-MAG-001",
        expected_root_cause="Missing pallet",
        operator_inputs=[
            "The conveyor is blocked and the HMI shows an error.",
            "It says 'No pallet present! Check pallet/sensor BG7.'",
            "BG7 LED is OFF",
            "No pallet on the carrier. It's completely empty.",
            "I'm getting a new pallet now. (loaded pallet) Okay, done. The machine is running again!"
        ],
        expected_metrics={
            "dialogue_turns": 5,
            "root_cause_accuracy": True,
            "confidence_min": 0.90,
            "time_max_minutes": 3.0
        }
    ),
    
    TestScenario(
        scenario_id="SCENARIO-001-B",
        scenario_name="No Pallet - Sensor Malfunction",
        expected_error="CP-AM-MAG-001",
        expected_root_cause="BG7 sensor malfunction",
        operator_inputs=[
            "Same error: 'No pallet present' but I know I loaded a pallet.",
            "The pallet is definitely there on the carrier.",
            "BG7 LED is OFF.",
            "The pallet is fully seated. Grasping lugs are positioned correctly.",
            "So the sensor must be broken?"
        ],
        expected_metrics={
            "dialogue_turns": 5,
            "root_cause_accuracy": True,
            "confidence_min": 0.80,
            "time_max_minutes": 3.5
        }
    ),
    
    # Error 2: Front Cover Already Present
    TestScenario(
        scenario_id="SCENARIO-002-A",
        scenario_name="Front Cover Present - Old Part Not Removed",
        expected_error="CP-AM-MAG-002",
        expected_root_cause="Old workpiece not removed",
        operator_inputs=[
            "Magazine line error. The HMI shows 'Front cover already present!'",
            "BG8 LED is ON.",
            "Yeah, there's a part on the pallet that shouldn't be there.",
            "I'll remove it now. (removes part) Okay, BG8 turned OFF. Pressing Repeat...",
            "Machine is running normally again!"
        ],
        expected_metrics={
            "dialogue_turns": 5,
            "root_cause_accuracy": True,
            "confidence_min": 0.90,
            "time_max_minutes": 3.0
        }
    ),
    
    # Error 3: Magazine is Empty
    TestScenario(
        scenario_id="SCENARIO-003-A",
        scenario_name="Magazine Empty - Out of Stock",
        expected_error="CP-AM-MAG-003",
        expected_root_cause="Magazine depleted",
        operator_inputs=[
            "Magazine is empty error on the HMI.",
            "BG5 LED is OFF.",
            "Yeah, we're out of parts. The magazine is empty.",
            "Getting new parts from inventory... (loads parts) Done refilling.",
            "BG5 is ON now. Pressing Repeat... it's working!"
        ],
        expected_metrics={
            "dialogue_turns": 5,
            "root_cause_accuracy": True,
            "confidence_min": 0.90,
            "time_max_minutes": 3.0
        }
    )
]
```

---

### 4. Build Evaluation Metrics and Test Runner

Define how to measure agent performance.

**Evaluation Metrics:**

```python
@dataclass
class EvaluationResults:
    """Results from running a test scenario."""
    
    scenario_id: str
    passed: bool
    
    # Core metrics
    root_cause_correct: bool
    confidence_final: float
    dialogue_turns: int
    duration_minutes: float
    
    # Target metrics
    target_accuracy: float = 0.85  # >85% correct diagnosis
    target_turns: int = 5  # <5 turns
    target_time_minutes: float = 3.0  # <3 minutes
    target_confidence: float = 0.85  # Confidence >85%
    
    # Scoring breakdown
    def calculate_score(self) -> float:
        """
        Calculate overall agent performance (0-100).
        
        - Root cause correct: 40 points
        - Confidence >0.85: 30 points
        - Turns <5: 20 points
        - Time <3 min: 10 points
        """
        score = 0
        
        if self.root_cause_correct:
            score += 40
        else:
            score += 40 * self.confidence_final  # Partial credit
        
        if self.confidence_final >= self.target_confidence:
            score += 30
        else:
            score += 30 * self.confidence_final
        
        if self.dialogue_turns <= self.target_turns:
            score += 20
        else:
            score += 20 * (self.target_turns / self.dialogue_turns)
        
        if self.duration_minutes <= self.target_time_minutes:
            score += 10
        else:
            score += 10 * (self.target_time_minutes / self.duration_minutes)
        
        return score
    
    def summary(self) -> str:
        """Return human-readable summary."""
        return f"""
Test: {self.scenario_id}
Result: {'✅ PASS' if self.passed else '❌ FAIL'}
Score: {self.calculate_score():.1f}/100

Metrics:
- Root Cause Correct: {self.root_cause_correct}
- Confidence: {self.confidence_final:.2f} (target: {self.target_confidence})
- Dialogue Turns: {self.dialogue_turns} (target: <{self.target_turns})
- Duration: {self.duration_minutes:.1f} min (target: <{self.target_time_minutes})
"""


class DiagnosticAgentTester:
    """Runs agent through test scenarios and evaluates performance."""
    
    def __init__(self, agent: DiagnosticAgent):
        self.agent = agent
        self.results = []
    
    def run_all_tests(self, scenarios: List[TestScenario]) -> dict:
        """Run all test scenarios and return aggregate results."""
        
        for scenario in scenarios:
            result = self.run_single_test(scenario)
            self.results.append(result)
        
        return self.generate_report()
    
    def run_single_test(self, scenario: TestScenario) -> EvaluationResults:
        """
        Simulate operator interaction and evaluate agent performance.
        
        Flow:
        1. Agent says greeting
        2. Feed operator inputs one by one
        3. Collect agent responses
        4. At end, check if diagnosis is correct
        """
        
        # Start conversation
        agent_greeting = self.agent.start_conversation()
        print(f"\n[AGENT]: {agent_greeting}")
        
        # Feed operator inputs
        for turn, operator_input in enumerate(scenario.operator_inputs, 1):
            print(f"[OPERATOR #{turn}]: {operator_input}")
            
            result = self.agent.process_operator_input(operator_input)
            agent_response = result["agent_response"]
            
            print(f"[AGENT]: {agent_response}")
        
        # Evaluate
        summary = self.agent.get_conversation_summary()
        
        evaluation = EvaluationResults(
            scenario_id=scenario.scenario_id,
            passed=True,  # Will update based on metrics
            root_cause_correct=(
                summary["error_identified"] == scenario.expected_error
            ),
            confidence_final=summary["confidence"],
            dialogue_turns=summary["total_turns"],
            duration_minutes=0.0  # Would be calculated in real test
        )
        
        # Check if passes all criteria
        evaluation.passed = (
            evaluation.root_cause_correct and
            evaluation.confidence_final >= evaluation.target_confidence and
            evaluation.dialogue_turns <= evaluation.target_turns
        )
        
        return evaluation
    
    def generate_report(self) -> dict:
        """Generate test report with aggregate metrics."""
        
        passed = sum(1 for r in self.results if r.passed)
        total = len(self.results)
        
        avg_confidence = sum(r.confidence_final for r in self.results) / len(self.results)
        avg_turns = sum(r.dialogue_turns for r in self.results) / len(self.results)
        accuracy_rate = sum(1 for r in self.results if r.root_cause_correct) / len(self.results)
        
        report = {
            "total_tests": total,
            "tests_passed": passed,
            "pass_rate": passed / total,
            "metrics": {
                "average_confidence": avg_confidence,
                "average_dialogue_turns": avg_turns,
                "root_cause_accuracy": accuracy_rate
            },
            "details": [r.summary() for r in self.results]
        }
        
        return report
```

---

## Expected Outcomes

### Deliverable 1: `src/diagnostic_agent.py`
- Location: `/Users/thewingman-hz/projects/p6-diagnostic-agent/src/diagnostic_agent.py`
- Content: DiagnosticAgent orchestrator class
- Key components:
  - `__init__()` — Load all knowledge bases
  - `start_conversation()` — Begin dialogue
  - `process_operator_input()` — Main loop
  - `_decide_next_action()` — Phase management
  - `_generate_response()` — LLM prompting
  - `_evaluate_diagnosis_confidence()` — Evidence validation
  - `_generate_resolution_guidance()` — Provide fix steps
- Dependencies: All prior goals (1-5) as input data

### Deliverable 2: `src/conversation_state.py`
- Location: `/Users/thewingman-hz/projects/p6-diagnostic-agent/src/conversation_state.py`
- Content: ConversationState dataclass + supporting utilities
- Tracks: phase, evidence collected, operator inputs, agent responses, transcript

### Deliverable 3: `tests/test_e2e_scenarios.py`
- Location: `/Users/thewingman-hz/projects/p6-diagnostic-agent/tests/test_e2e_scenarios.py`
- Content: TestScenario definitions + DiagnosticAgentTester class
- 6-9 test scenarios (2-3 per error)
- Evaluation framework (metrics, scoring, report generation)
- Executable test runner

---

## Implementation Notes

### LLM Integration Strategy

The agent uses a **small local LLM** (GPT-2, Llama 2, Mistral) with **structured prompts**:

```python
# Load LLM (example with Hugging Face Transformers)
from transformers import AutoTokenizer, AutoModelForCausalLM

def load_llm_model(model_path: str):
    """Load a small local LLM."""
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    model = AutoModelForCausalLM.from_pretrained(model_path)
    
    def generate(prompt: str, max_tokens: int = 150, temperature: float = 0.3) -> str:
        inputs = tokenizer.encode(prompt, return_tensors="pt")
        outputs = model.generate(
            inputs,
            max_length=len(inputs[0]) + max_tokens,
            temperature=temperature,
            top_p=0.9,
            do_sample=True
        )
        response = tokenizer.decode(outputs[0], skip_special_tokens=True)
        return response[len(prompt):].strip()  # Return only new text
    
    return type('LLM', (), {'generate': generate})()
```

**Key Settings for Dialogue:**
- `temperature=0.3` (low = more consistent, less random)
- `max_tokens=150` (short responses, focused)
- `top_p=0.9` (nucleus sampling, avoids extremes)

---

### Phase-Based Prompt Templates

Each phase gets a specialized prompt template:

```python
PHASE_PROMPTS = {
    1: "You are greeting a factory operator with an equipment problem...",
    2: "You are helping the operator describe what they observe...",
    3: "You are systematically gathering evidence to identify root cause...",
    4: "You are confirming the root cause with the operator...",
    5: "You are providing step-by-step instructions to fix the problem..."
}
```

---

### Deterministic vs. Adaptive Behavior

**Deterministic:**
- Phase transitions (based on evidence sufficiency)
- Evidence requirements (same questions always asked)
- Resolution steps (from Goal 1 data)

**Adaptive:**
- LLM phrasing (varies naturally within template)
- Follow-up questions (based on operator clarity)
- Escalation (suggest lab manager if stuck)

---

### Handling Edge Cases

**Operator is unclear:**
```
Operator: "Uh... I think something is wrong?"
Agent: "I see. Let's figure this out together. Start with this:
        Is the equipment completely stopped, or is something still moving?"
```

**Operator contradicts earlier statement:**
```
Turn 3 - Operator: "I loaded the pallet"
Turn 5 - Operator: "Actually, I didn't"
Agent: "I want to make sure I have this right. Right now, looking at the 
        carrier, is there a pallet on it?"
```

**Agent reaches confidence limit:**
```
After 2 clarification attempts, confidence still <0.70
Agent: "I'm having trouble pinpointing the exact issue. 
        Let me connect you with the lab manager for a sensor inspection."
```

---

## Success Criteria

✅ **Agent Architecture**
- [ ] DiagnosticAgent class loads all data without errors
- [ ] Can start conversation (Phase 1)
- [ ] Can process operator input and respond (main loop)
- [ ] Transitions between phases correctly
- [ ] Generates coherent LLM prompts

✅ **Dialogue Quality**
- [ ] Conversations are <5 turns
- [ ] Root cause accuracy >85% across test scenarios
- [ ] Confidence scores meaningful (high for clear cases, lower for ambiguous)
- [ ] No hallucination (LLM stays within templates)

✅ **Test Coverage**
- [ ] 6-9 test scenarios covering all errors
- [ ] Each scenario has expected metrics
- [ ] Test runner produces readable report
- [ ] Pass rate >80% (4+ out of 5 scenarios)

✅ **Ready for Operator Use**
- [ ] Agent can be run interactively (operator types, agent responds)
- [ ] Conversation transcript is saved
- [ ] Results summary shows diagnosis accuracy and confidence

---

## Questions Before Drafting

- Should we support conversation resumption? (e.g., operator leaves, comes back later)
- Should we log all conversations for training future versions?
- Should resolution steps include "undo" instructions if operator makes mistake?

---

## How to Use the Completed Agent

```bash
# 1. Start the interactive agent
python -m p6_diagnostic_agent.interactive

# 2. Agent greets you
# Agent: "Hello, I'm here to help troubleshoot your equipment. 
#         What CP-F equipment are you working with today?"

# 3. You (operator) describe problem
# You: "The CP-AM-MAG just stopped. HMI shows 'No pallet present'."

# 4. Agent guides you through diagnosis
# Agent: "I can help. Let me ask a few questions..."
# ...continues conversation...

# 5. Agent provides resolution
# Agent: "The issue is a missing pallet. Here's how to fix it:
#         1. Get an empty pallet with upward-facing grasping lugs
#         2. Load it on the carrier..."

# 6. You confirm fix works
# You: "Done! Machine is working again!"

# 7. Conversation ends with summary
# Agent: "Great! I diagnosed 'No pallet present' with 95% confidence 
#         in 4 dialogue turns. Full transcript saved."
```

---

## Next Steps (After This Goal)

Once all deliverables are complete:
1. Commit: `git add . && git commit -m "Goal 6: Complete diagnostic agent with integration and testing"`
2. Test with Claude Code (run test scenarios)
3. Polish and document for operator use
4. Ready for prototype validation

---

**Last Updated:** Feb 8, 2026  
**Author:** Wingman  
**Project:** P6 Diagnostic Agent Prototype
