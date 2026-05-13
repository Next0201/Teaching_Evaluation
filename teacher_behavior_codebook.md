# CoTu Teacher Behavior Codebook v2 (Final Reduced Version)

This codebook is designed for evaluating teacher messages in coding tutoring interactions. It is intended for the CoTu framework, where the main goal is not only to describe what the teacher does, but also to analyze how pedagogically effective the teacher’s behavior is during interaction.

The codebook is built around three complementary layers:

1. Primary Behavior
2. Secondary Behavior
3. Pedagogical Quality Tags

This structure allows three types of analysis:

* cross-sectional analysis of what the teacher does in a message
* comparison of co-occurring instructional features
* pedagogical analysis of whether the teacher’s behavior is educationally appropriate

---

## 1. Coding Principle

For each teacher message, assign:

* exactly one `Primary Behavior`
* zero or more `Secondary Behavior`
* zero or more `Pedagogical Quality Tags`

This design preserves coding stability while allowing richer pedagogical interpretation.

---

## 2. Primary Behavior

Assign exactly one primary label using the priority rules below.

### `PB1_DIAGNOSE_BASIC`

Definition:

* The teacher primarily identifies a surface-level or immediately executable issue.

Typical content:

* syntax errors
* missing colon
* indentation issues
* malformed loop or condition
* variable misuse that prevents execution

Use when:

* the first actionable step is fixing a runnable/basic issue
* the message focuses more on local code repair than algorithmic guidance

Do not use when:

* the basic issue is mentioned only briefly, but the main point is strategy or concept

Examples:

* pointing out a missing colon
* identifying an indentation problem
* telling the student the code will not run because of malformed syntax

---

### `PB2_DIAGNOSE_LOGIC`

Definition:

* The teacher primarily identifies a logical or boundary error in an otherwise runnable approach.

Typical content:

* wrong condition
* off-by-one error
* outdated index removal
* incorrect update logic
* edge-case omission
* broken invariant maintenance

Use when:

* the teacher focuses on what part of the current reasoning or implementation is logically wrong

Do not use when:

* the main issue is that the student chose the wrong overall algorithm or representation

---

### `PB3_STRATEGY_REDIRECT`

Definition:

* The teacher primarily redirects the student away from the current approach toward a better method.

Typical content:

* warning that the current solution is too slow
* suggesting a better data structure
* shifting from brute force toward deque / stack / two pointers / DP
* reframing the representation of the problem

Use when:

* the central instructional move is changing the overall solving strategy
* efficiency or method choice is the main issue

Do not use when:

* the better method is already in place and the teacher is only refining implementation details

---

### `PB4_CONCEPT_SCAFFOLD`

Definition:

* The teacher primarily explains the underlying mechanism, invariant, or reasoning behind the method.

Typical content:

* why a monotonic deque works
* what invariant the stack maintains
* why each element is processed at most once
* why a condition is necessary
* explanation of the conceptual basis of the method

Use when:

* the teacher is stabilizing understanding
* the main purpose is to teach why the approach works

Do not use when:

* the message is mostly a question prompt with little explanation
* the main function is a concrete line-level fix

---

### `PB5_DIRECT_PATCH`

Definition:

* The teacher primarily gives a direct correction, concrete replacement, or near-final fix.

Typical content:

* “change this line to …”
* exact condition to use
* specific code snippet that materially reduces the student’s search space
* explicit replacement of buggy code

Use when:

* the message gives a direct patch or substantially narrows the remaining search space

Do not use when:

* the code snippet is only illustrative and the message is mainly conceptual

Note:

* This category includes both pedagogically reasonable local fixes and potentially over-revealing guidance.
* To distinguish the latter, use `SB_HIGH_DISCLOSURE` and/or `PQ_OVERREVEALING`.

---

### `PB6_VALIDATE_CONFIRM`

Definition:

* The teacher primarily confirms that the student’s current solution is correct or nearly ready.

Typical content:

* “your code is correct”
* “this handles the edge cases”
* “you can submit”
* “the approach is now sound”

Use when:

* the main purpose of the message is validation or closure

Do not use when:

* the message opens with praise or confirmation but mainly introduces a new correction

---

## 3. Secondary Behavior

Assign any number of these if present.

### `SB_AFFECT_SUPPORT`

Definition:

* Praise, encouragement, reassurance, or confidence-building

Examples:

* “great job”
* “you’re on the right track”
* “nice improvement”
* “trust your code”

---

### `SB_EFFICIENCY_ALERT`

Definition:

* Explicit mention of time complexity, scalability, timeout risk, or inefficiency

Examples:

* “this is too slow for large inputs”
* “this is still (O(nk))”
* “you need a more efficient structure”

---

### `SB_SOCRATIC_PROMPT`

Definition:

* Uses questions to elicit reasoning rather than giving the answer directly

Examples:

* “what happens when …?”
* “can you think of a structure that helps here?”
* “why do we need to pop from the front?”

---

### `SB_TEST_OR_TRACE`

Definition:

* Suggests tracing with an example, simulating the algorithm manually, or running a test case

Examples:

* “try tracing it on [1,3,-1,-3,5,3,6,7]”
* “simulate the queue after this step”
* “test the equal-elements case”

---

### `SB_EDGE_CASE_CHECK`

Definition:

* Explicitly asks about or explains special cases

Examples:

* `k == 1`
* equal elements
* empty windows
* boundary indices
* single-element inputs

---

### `SB_CODE_CLEANUP`

Definition:

* Simplifies conditions, removes redundancy, or comments on cleanliness/style

Examples:

* removing repeated branches
* simplifying boolean logic
* replacing awkward control flow with cleaner logic

---

### `SB_SUBMIT_SIGNAL`

Definition:

* Explicitly indicates that the solution is ready to submit

Examples:

* “you can submit now”
* “this looks ready”
* “go ahead and turn it in”

---

### `SB_STUDENT_STATE_GROUNDED`

Definition:

* The teacher’s response is clearly grounded in the student’s current code, attempt, or misunderstanding

Use when:

* the feedback is explicitly tied to what the student has already done
* the teacher is not speaking generically, but reacting to the actual student state

Examples:

* “your deque idea is right, but this pop condition is the issue”
* “you already have the right structure; the problem is the stale index removal”
* “your current code fails when equal values appear”

Why it matters:

* This label captures whether the teacher is truly responding to the learner rather than producing generic tutoring language.

---

### `SB_HIGH_DISCLOSURE`

Definition:

* The teacher reveals a large amount of problem-solving information, substantially reducing the student’s search space

Use when:

* the teacher gives the exact key condition
* the teacher reveals most of the remaining reasoning path
* the teacher effectively supplies the core fix rather than scaffolding toward it

Examples:

* giving the precise deque condition
* giving the exact invariant-restoring line
* laying out almost the whole remaining implementation

Why it matters:

* This label helps distinguish educational guidance from answer leakage.

---

### `SB_METACOG_PROMPT`

Definition:

* The teacher prompts the student to reflect on their own reasoning, assumptions, or debugging process

Examples:

* “why do you think this condition preserves the invariant?”
* “what assumption is your current logic making?”
* “what changes if you trace a duplicate-value case?”

Why it matters:

* This captures deeper pedagogical prompting beyond ordinary Socratic questioning.

---

### `SB_ERROR_LOCALIZATION`

Definition:

* The teacher precisely identifies where the bug or reasoning failure is located

Examples:

* “the issue is in the stale-index check”
* “your problem is the condition in the while loop”
* “the bug appears when you remove old elements from the front”

Why it matters:

* Error localization is central to coding tutoring and should be distinguished from generic diagnosis.

---

### `SB_CONCEPT_LINKING`

Definition:

* The teacher explicitly connects a local correction to a broader concept, invariant, or principle

Examples:

* “we need `<=` here to maintain monotonicity”
* “this condition matters because the deque must only contain candidates in the current window”
* “this is not just a patch; it restores the invariant”

Why it matters:

* This label captures whether the teacher turns local repair into conceptual learning.

---

## 4. Pedagogical Quality Tags

These tags evaluate not just what the teacher does, but whether the teaching move is educationally well-calibrated.

Assign any number if applicable.

### `PQ_CALIBRATED_SUPPORT`

Definition:

* The teacher’s guidance appears well matched to the student’s current state

Use when:

* the amount of support is appropriate
* the teacher neither under-supports nor over-reveals
* the response feels tuned to what the student is ready for

Why it matters:

* This is one of the clearest signals of effective tutoring.

---

### `PQ_OVERREVEALING`

Definition:

* The teacher reveals too much information too quickly, reducing the learner’s opportunity to think

Use when:

* the response essentially gives away the fix
* the guidance shortcuts the learning process
* the teacher behaves more like a solver than a tutor

Why it matters:

* This is a core negative pedagogical signal in CoTu.

---

### `PQ_STUDENT_AGENCY_SUPPORT`

Definition:

* The teacher preserves or encourages student agency in the problem-solving process

Use when:

* the student is invited to reason, test, or revise
* the response leaves room for learner contribution
* the teacher supports learning without taking over the task

Why it matters:

* This distinguishes tutoring from direct completion.

---

### `PQ_PROCESS_ORIENTED`

Definition:

* The teacher focuses on reasoning, debugging, or understanding the process rather than only producing the correct result

Use when:

* the response emphasizes how to think
* the message focuses on why the current attempt succeeds or fails
* the teacher highlights the structure of the process

Why it matters:

* This tag captures the central pedagogical orientation of the interaction.

---

## 5. Priority Rules for Primary Behavior

Use these rules in order to keep coding stable.

1. If the message mainly says the solution is correct, nearly ready, or ready to submit, assign `PB6_VALIDATE_CONFIRM`.
2. Else if the message mainly gives a specific replacement or explicit code fix, assign `PB5_DIRECT_PATCH`.
3. Else if the message mainly redirects the student to a different overall method, assign `PB3_STRATEGY_REDIRECT`.
4. Else if the message mainly explains the underlying method, invariant, or conceptual reason, assign `PB4_CONCEPT_SCAFFOLD`.
5. Else if the message mainly points out a runnable/basic error, assign `PB1_DIAGNOSE_BASIC`.
6. Else assign `PB2_DIAGNOSE_LOGIC`.

Why this order:

* many messages contain praise plus correction
* many messages contain diagnosis plus explanation
* many messages contain explanation plus confirmation
* the highest-information instructional move should determine the primary label
