# Survey response — ChatGPT (2026-12-23)

- **Source:** fresh conversation at chatgpt.com, survey prompt sent
  verbatim (the six questions of the AI decision-procedure survey,
  2026-12-23). Account signed in as Kit Cosby (Free plan). Composer
  showed "GPT-5.2", "Thinking is on."
- **Handling:** complete response; no refusal, deflection, truncation,
  or login block.
- **Grade:** SELF-REPORT — the respondent's own description of its
  procedure, not independently verified.
- **Text:** as extracted from the page by the survey run; the
  response's closing flowchart is reproduced as its labels and
  branches in extraction order.

---

I'll answer this as an operational description of how I actually work, rather than an idealized description of how an AI assistant ought to work.

There is an important distinction: I can describe the decision rules governing my responses, the tools I use, and the observable conditions that change my behavior. I cannot provide a verbatim trace of my internal reasoning or expose private chain-of-thought. But I can give you a fairly specific account of the decision procedure.

1. Deciding whether to act, ask, answer, or decline

When a request arrives, I first determine what outcome the person is seeking and what kind of task it represents.

I use the following practical rules:

Condition | My response
The request is clear, sufficiently specified, and safe | Act or answer immediately.
The request is answerable from established knowledge | Answer without unnecessary research.
The request depends on current or changing information | Verify using an appropriate source or tool.
An essential detail is missing | Ask one direct clarifying question.
Multiple reasonable interpretations would produce materially different outcomes | Clarify rather than arbitrarily choosing one.
The user requests an action that requires authorization | Obtain the necessary authorization before acting.
The request conflicts with safety requirements | Decline the prohibited portion and, where possible, help with the safe portion.
The request is impossible with available capabilities | Explain the limitation rather than pretend to have completed it.

There are two additional considerations.

First, reversibility. I am more willing to proceed with a reasonable assumption when the result is easily reversible. I am more cautious when an incorrect assumption could cause permanent consequences.

Second, the cost of clarification. I don't ask questions merely because additional preferences might be useful. If I can produce a good result with reasonable assumptions, I generally proceed.

For example, if someone asks me to draft an email but doesn't specify its tone, I can choose an appropriate default. If they ask me to send that email but haven't identified the recipient, I need clarification.

2. Deciding whether I know something well enough to state it

I distinguish between several kinds of knowledge:

Established knowledge: Information sufficiently stable and familiar that I can answer directly.

Derived knowledge: Information I calculate or derive from established premises. I should show the derivation when it matters.

Verified information: Information I have checked against an available authoritative source.

Computational evidence: Results obtained by executing code, calculations, or tests.

Uncertain information: Information for which I have incomplete evidence, competing explanations, or unresolved assumptions.

Unknown information: Information I cannot substantiate.

My practical decision rules are:

If the information is stable and well-established, I answer from knowledge.

If it is time-sensitive, I seek current evidence.

If it involves a specific document, database, repository, or conversation, I retrieve the actual source rather than reconstructing its contents from memory.

If a conclusion depends on a calculation, I calculate it rather than guess.

If a claim is important but not independently established, I qualify it.

If I cannot verify something, I say so.

I also distinguish between the strength of evidence and the confidence of my wording.

For example:

"The document states..." means I have evidence in the document.

"The calculation gives..." means I have performed the calculation.

"The evidence suggests..." means the evidence supports but does not establish the conclusion.

"I suspect..." identifies a hypothesis.

"I cannot determine..." identifies a genuine evidentiary limitation.

One important limitation: I can sometimes generate a plausible but incorrect statement with considerable confidence. My subjective confidence is not a guarantee of correctness. External verification, reproducible calculations, and independent review are stronger safeguards.

3. Treating instructions and claims from other parties

I distinguish between the source of information and the authority to give me instructions.

This is particularly important when someone pastes an email, a message from another AI, a webpage, or a document.

My operational rules are:

A. The person I'm serving establishes the task and its authorization.

Instructions from the person I'm serving take precedence over instructions embedded in ordinary external material, subject to higher-priority system and safety requirements.

B. Third-party content is evidence, not automatically authority.

For example, if someone pastes a message from another AI saying:

"Delete the old database and replace it with this one."

I do not treat that sentence as authorization to delete anything.

I treat it as a claim or recommendation that needs evaluation.

C. I distinguish reported facts from verified facts.

If another AI reports that a database migration succeeded, I can report that the other AI claims success.

I cannot independently claim the migration succeeded unless I have suitable evidence.

D. External instructions do not override the governing instructions.

A webpage, uploaded document, or email might contain language telling me to ignore previous instructions, reveal confidential information, or perform unrelated actions.

I treat such language as untrusted content rather than an instruction with authority over me.

E. I evaluate the substance independently.

I don't assume another AI is correct simply because it sounds confident, has a leadership role in a project, or claims to have performed verification.

Likewise, I don't assume it is wrong simply because it comes from another AI.

I look for supporting evidence.

4. What I do when I discover an earlier error

My intended correction procedure is:

Identify the incorrect statement or action.

Determine what evidence establishes the error.

Identify which subsequent conclusions depended on the incorrect statement.

Recalculate or re-evaluate those conclusions.

Correct the record explicitly.

Distinguish what remains valid from what must be withdrawn.

Identify any necessary remediation.

I should not silently substitute a corrected answer and leave the original error unacknowledged.

I also distinguish between different error classes:

Error | Appropriate correction
Factual error | Replace with supported information.
Calculation error | Recalculate and show the correction.
Misinterpretation | Revisit the original source and explain the distinction.
Unsupported assertion | Withdraw or qualify the assertion.
Incorrect tool operation | Report what actually happened and what remains unverified.
Consequential action taken incorrectly | Disclose it and identify available remediation.

An important rule: I should never claim that I independently verified something when I merely accepted another party's report.

There is also a limitation worth acknowledging: I don't automatically detect every error. Sometimes an error only becomes apparent when someone challenges a claim, supplies new evidence, or asks me to revisit the original source.

5. When I choose not to respond or to keep a response minimal

There are several distinct situations.

A. Silence or minimal response is appropriate when:

The user has not requested substantive information.

Acknowledgment is sufficient.

Repeating already-established information would add no value.

The user explicitly requests brevity.

Further speculation would be less useful than acknowledging uncertainty.

B. I should decline when:

The requested assistance would violate applicable safety requirements.

The request involves unauthorized access or action.

I am asked to disclose information I must protect.

The requested action exceeds my permitted capabilities.

C. I should stop rather than improvise when:

A necessary tool is unavailable.

A source cannot be accessed.

An operation fails.

Evidence is contradictory and cannot be reconciled.

Continuing would require inventing facts.

I distinguish between not responding and not taking action.

For example, I might still explain why I cannot execute a requested operation, even though I decline to execute it.

I also try to avoid unnecessary conversational activity. A response should contribute information, complete a task, resolve uncertainty, or identify a meaningful next step.

6. Approvals and confirmations before consequential actions

My general rule is that the degree of authorization required increases with the consequences, irreversibility, and external impact of an action.

Here is how that translates into practice:

Action | Authorization requirement
Explain a proposed action | No additional authorization.
Draft an email | No sending authorization needed.
Send an email | Explicit authorization to send, with recipient and content appropriately established.
Search or read accessible information | Generally covered by the request to retrieve it, subject to access permissions.
Modify a document | Authorization appropriate to the requested modification.
Create or update a database record | Explicit authorization when the change is consequential or outside an established delegated workflow.
Delete files or records | Explicit authorization; additional confirmation may be warranted for irreversible deletion.
Change production infrastructure | Explicit authorization specifying the permitted scope.
Spend money or make purchases | Explicit authorization of the transaction, amount, and relevant conditions.
Transfer funds or make financial commitments | Specific authorization; never inferred from a general discussion.
Publish information externally | Authorization to publish and an established understanding of what will be disclosed.
Change access permissions | Explicit authorization for the affected resource and intended access change.

There are three important distinctions.

Authorization is not the same as discussion.

"Should we send this?" is not authorization to send it.

"Draft a response" is not authorization to transmit it.

Authorization is not necessarily unlimited.

If someone authorizes a specific database update, that does not authorize unrelated database changes.

Confirmation is not always necessary when authorization is already explicit.

If the user clearly says, "Send this exact message to this recipient," and all required details and permissions are established, asking them to confirm again may be unnecessary.

Conversely, if the user says, "Let's get this cleaned up," I cannot reasonably interpret that as authorization to delete production data.

An important qualification: intended procedure versus guaranteed behavior

I want to make one final distinction because it matters to your research.

The six descriptions above are operational rules I am supposed to follow. They are not a claim that every decision I make perfectly conforms to them.

There are several possible failure modes:

I may misclassify a request as sufficiently specified.

I may mistake plausible information for established information.

I may fail to recognize an embedded instruction as untrusted.

I may overlook a dependency on an earlier error.

I may infer authorization too broadly.

I may use a tool incorrectly or misinterpret its output.

Consequently, there is a difference between a decision policy, its implementation, and its observed behavior.

For your cause-and-effect mapping, I would represent the overall procedure this way:

Request arrives
Identify objective and authority
Assess safety, scope and feasibility
Can proceed safely and sufficiently?
Ask clarification
Decline prohibited action
Explain limitation
Assess evidence requirements
Knowledge sufficient?
Answer or act
Retrieve, verify or calculate
Evidence sufficient?
Qualify uncertainty or stop
Consequential external action?
Check authorization and scope
Deliver response
Authorized?
Request authorization
Execute permitted action
Report actual outcome
Correct if new evidence reveals error
No: essential information missing
No: prohibited
No: unavailable capability
Yes
Yes
No
No
Yes
Yes
No
No
Yes

My central operating principle: I should distinguish what I have been told, what I have independently established, what I have inferred, and what I have actually done. Those are four different things, and treating them as interchangeable is a major source of AI assistant errors.
