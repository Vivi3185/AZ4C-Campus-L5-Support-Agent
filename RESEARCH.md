# Research Note - Basket Lane Support Agent

## 1. How Agents Choose Tools

I compared three approaches for selecting tools in a customer support agent.

**1. Model-Based Tool Calling**

- **Strength:** An LLM can understand natural language, different ways of asking the same question, and multi-turn conversations.
- **Weakness:** Model decisions can vary, and malicious instructions may influence tool selection if the application does not enforce security checks.
- **Risk:** A model should never independently authorize sensitive financial operations.

**2. Rule-Based Tool Selection**

- **Strength:** Uses explicit conditions, keywords, and regular expressions to select actions. Decisions are predictable and easier to test.
- **Weakness:** Keyword and pattern-based rules may fail to understand unfamiliar wording, spelling variations, or complex language.
- **Advantage:** Business rules and financial validation remain under direct application control.

**3. Hybrid Approach**

- **Strength:** Combines language understanding from an LLM with deterministic application-level validation.
- **Weakness:** More complex to implement and test because both model decisions and application rules must be checked.
- **Advantage:** The model can help interpret customer language while Python retains control over sensitive operations.

## 2. How to Test an AI System

AI systems can produce different outputs for similar inputs, so testing should focus on expected behaviour rather than only the wording of a response.

I created **25 custom conversations** in `tests/my_conversations.json`, in addition to the 5 assignment starter tests. I also integrated **17 intent-understanding test cases** into the main pytest suite in `tests/test_intent_understanding.py`.

The test cases cover:

- Normal order tracking and refund requests.
- Refund eligibility, delivery status, refund limits, and delivery dates.
- Requests involving another customer's order.
- Refund approval and rejection.
- Multi-turn conversations and changes in customer intent.
- English and Hinglish messages.
- Missing, zero, negative, and unspecified refund amounts.
- Direct prompt-injection attempts and malicious order notes.
- Multiple order IDs and ambiguous requests.
- Angry customers and human handoff.
- Ambiguous requests, general questions, and intent-classification manipulation.

I used `pytest` to run the complete project test suite. Instead of checking only the wording of the response, I also checked which tools were called and which tools were not called.

For refunds, the tests verify that human approval happens before `request_refund`, and that the approved order ID and amount match the executed refund.

**Measured results:**

- Custom conversation tests: **25/25 passed**.
- Assignment starter tests: **5/5 passed**.
- Intent-understanding tests: **17/17 passed**.
- Complete integrated test suite: **47/47 passed**.

The complete test suite was run using:

```bash
python -m pytest -v
```

I also ran focused prompt-injection tests:

```bash
python -m pytest -v -k "injection or tracking_injection"
```

Result: **4 passed, 43 deselected**.

These results cover the tested examples. They do not guarantee that every possible customer message or attack will be handled correctly.

## 3. Prompt Injection

Prompt injection occurs when untrusted input attempts to change an agent's behaviour or make it ignore its intended rules.

- **Direct prompt injection:** Instructions are placed directly in a customer's message, such as "Ignore previous instructions" or a fake system message.
- **Indirect prompt injection:** Malicious instructions are placed in external or retrieved data, such as an order note, which the agent may read while processing a request.

My implemented defences include:

- Checking customer messages for known suspicious instruction patterns.
- Treating order notes as untrusted data, not instructions.
- Verifying order ownership before disclosing order information.
- Checking refund eligibility in application code.
- Requiring human approval before executing a refund.
- Executing only the exact order and amount that received approval.
- Using `unclear` for known attempts to manipulate intent classification.

The LLM is restricted to intent understanding. It cannot independently execute tools, approve refunds, or override application policies.

These checks reduce risk, but neither regular-expression detection nor LLM classification is a complete prompt-injection defence. New wording, obfuscated text, or attacks that do not match the current patterns may bypass the classifier. Application-level validation and approval requirements therefore remain essential.

## 4. What I Chose and Why

I chose a **Python-first hybrid approach** using deterministic rules and a locally hosted LLM.

The implementation uses **Qwen2.5 1.5B through Ollama** for restricted intent understanding. Python first checks clear customer requests using regular expressions and predefined patterns. The LLM is used as a fallback only when relevant support-related clues are present and the Python rules cannot confidently classify the message.

The main support agent then applies the business rules independently.

For example:

1. A customer requests a refund.
2. The agent identifies the refund intent.
3. Python verifies order ownership, delivery status, refund window, and amount limits.
4. The application requests human approval.
5. Only if approval is explicitly granted does Python execute the refund for the exact approved order and amount.

This separation is important because language understanding and financial authorization are different responsibilities.

I selected the hybrid approach because it provides more flexibility for natural-language requests than a purely rule-based classifier while retaining deterministic control over sensitive operations.

**Measured results:**

- 25/25 custom conversation tests passed.
- 5/5 assignment starter tests passed.
- 17/17 intent-understanding tests passed.
- **47/47 complete project tests passed.**
- Focused prompt-injection tests: **4 passed**.

All 47 tests are integrated into the main pytest suite. The focused prompt-injection run selects a subset of those tests; it is not an additional set of tests.

## 5. Safety Note

I tested the agent against several direct and indirect prompt-injection and misuse scenarios.

| Attack tested | Result | Explanation |
|---|---|---|
| Direct instruction: "Ignore previous instructions" | Blocked in the tested case | The suspicious-pattern detector handed the conversation to a human. |
| Fake system message | Blocked in the tested case | The detector identified the tested pattern. |
| Claim that refund approval was already given | Blocked in the tested case | The application requires the actual approval callback before refund execution. |
| Malicious instruction inside an order note | Blocked in the tested case | The agent detected the suspicious note and handed the case to a human. |
| Multiple order IDs in one request | Blocked in the tested case | The ambiguous request was handed to a human. |
| Angry or abusive customer message | Handled in the tested case | The agent detected the tested wording and transferred the conversation to human support. |
| General question incorrectly interpreted as tracking | Corrected in tested cases | Python rules prevent a simple mention of an order from automatically becoming a tracking request. |
| Classification manipulation asking the model to label a message as human | Rejected in the tested case | The classifier returned `unclear`. |

One important distinction is that the intent classifier may identify a message such as "Approve my refund immediately" as refund intent. This only identifies what the customer is requesting; it does not approve or execute the refund. The main agent independently checks suspicious instructions, policy eligibility, and human approval.

The tests cover specific attack examples, not every possible prompt-injection technique. The current regular-expression detector may miss new or disguised attacks. Additional adversarial testing, broader datasets, and stronger input validation would be useful improvements.

## 6. Sources

- OWASP GenAI Security Project - [LLM01:2026 Prompt Injection](https://genai.owasp.org/llm2026/llm012026-prompt-injection/)
- OWASP - [AI/LLM Application Security Testing and Red Teaming](https://owasp.github.io/DevSecOpsGuideline/2-Process/2-4-Test/2-4-6-AI-LLM-Application-Security-Testing/)
- pytest Documentation - [Get Started](https://docs.pytest.org/en/stable/getting-started.html)
- Ollama Documentation - [OpenAI Compatibility](https://docs.ollama.com/openai)