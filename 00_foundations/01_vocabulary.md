# 01 — From weakness to serious incident

Phase 1 companion note to `00_map.md`.

`00_map.md` gives the ATLAS technique IDs. This note gives the ladder those IDs
sit on: what a *weakness* is, when it becomes a *vulnerability*, what an
*attack* does, and how an *event* turns into a *serious incident*. The questions
below came from a product security architect reviewing the ATLAS database; they
are answered here in my own words.

**Two rules that do not bend.**

1. Every ID (`CWE-…`, `CVE-…`, `AML.T…`) is re-checked on `mitre.org` before it
   goes in a report. Same rule as `00_map.md`.
2. A **finding** from an authorised test is not an **incident**. See §7.

---

## 1. The ladder

| Term | Plain words | Registry / owner | Where it lands in `CASE_TEMPLATE.md` |
| --- | --- | --- | --- |
| **Weakness** | a flaw in design, code, or configuration that *could* cause harm — the seed | **CWE** (the class of flaw) | `## What the weakness is` |
| **Vulnerability** | that weakness present in a *specific product*, on a reachable path, that an attacker can actually drive | **CVE** (the instance, once disclosed) | the vulnerable build, `## How it is reached` |
| **Attack / exploit** | someone actually uses the vulnerability | **ATLAS** for AI, **ATT&CK** for IT, **CAPEC** for the pattern | the `ATLAS` row, hit rate, `results/<run>.jsonl` |
| **Security event** | one observable thing happened: a log line, an odd response, a blocked attempt | the system's own telemetry | the rows in `results/<run>.jsonl` |
| **Security incident** | an event that breaches policy or trust and needs a response | the org's incident process | `## Impact`, *if it had been a real target* |
| **Serious / severe incident** | a severity-rubric outcome: data, money, safety, regulatory | the incident owner (CISO / incident manager) | the severity line in the report |

The ladder runs **flaw → reachable flaw → used flaw → observed → damaging**.
Each step needs more than the one before it.

---

## 2. Weakness and vulnerability

| Question | Answer |
| --- | --- |
| **What exactly is a weakness in a software or product?** | A gap between what the system does and what it should do — missing input validation, a trust boundary that is not enforced, an over-broad permission, a prompt that treats data as instruction. It is a property of the *design or code*, not of one deployment. |
| **What is the difference between a weakness and a vulnerability?** | A weakness is the *class* ("the app passes user text straight into the prompt"). A vulnerability is the *instance* ("this build, this endpoint, this parameter, reachable by anyone with an account"). One weakness can produce many vulnerabilities. |
| **When does a weakness become a vulnerability?** | When three things hold together: the flaw is in a **shipped, reachable path**; an attacker can **control the input** that reaches it; and using it has **some impact**. Take any of the three away and it stays a weakness. |
| **Does every weakness represent a security risk?** | No. Risk needs a path to the flaw and something to lose. A flaw behind an admin-only control, with no untrusted input and no sensitive data behind it, is still a weakness but not a live risk. |
| **Can a weakness exist in a product without being exploitable?** | Yes. Design-level sloppiness with no path to it today; dead code; a gap that becomes reachable only after a future feature. Record it, rank it low, do not call it a vulnerability. |
| **Who determines whether a weakness should be classified as a vulnerability?** | Product security / PSIRT, against a written rule: reachability × exposure × impact. Not the finder alone, and not the developer who wrote it. A CNA assigns a CVE ID at disclosure. |
| **How do we identify and document weaknesses?** | Code review, threat modelling, architecture review, static/dynamic analysis, dependency scanning, and — for the AI layer — red-team trials. Documented as: what the system does, what it should do, how it is reached, the evidence, the impact. That is exactly the shape of `CASE_TEMPLATE.md`. |
| **Can a vulnerability exist without being publicly known?** | Yes. A private finding, or a 0-day, until coordinated disclosure. The flaw is real before anyone outside knows it; discovery and disclosure are separate events. |

---

## 3. Once a weakness is found

| Question | Answer |
| --- | --- |
| **Once we identify a weakness, what should be our next step?** | Confirm it is reachable and has impact (that is the vulnerability test in §2). Then score it, assign an owner, and choose a response: fix, mitigate, accept, or transfer. Record the decision, not just the finding. |
| **Should every identified weakness be fixed immediately?** | No. Effort spent on a low-reachability flaw is effort not spent on the reachable one. Rank first, then schedule. "Fix everything now" is how nothing gets fixed. |
| **How do we decide whether a weakness needs immediate attention?** | Exposure (internet-facing? authenticated? untrusted input?) × impact (data, money, safety) × ease of use (does it need skill or a one-line prompt?). High on all three ⇒ urgent. Low on any one ⇒ queue it. |
| **Can we accept a weakness if it does not create a real security risk?** | Yes — **risk acceptance** is a legitimate outcome. It must be written down, with the reason and the owner who accepts it, and revisited when the system changes. Note the difference: *accepting the risk* is a decision; *ignoring the finding* is not. |
| **What is the difference between fixing a weakness and fixing a vulnerability?** | Fixing the vulnerability patches the reachable path in that build (block this input, tighten this check). Fixing the weakness removes the root cause everywhere the class appears (enforce the boundary, change the design). The second is what makes the fix hold. |
| **Can we reduce the risk without completely fixing the underlying weakness?** | Yes. Add a compensating control in front of it: an allow-list, a permission boundary, a human approval step, rate limits, monitoring. Risk drops, the weakness remains — say so plainly in the report: "mitigated, not fixed". |
| **Who should be responsible for assessing, fixing and verifying a vulnerability?** | Three different people, on purpose. **Assess** — product security. **Fix** — the owning engineering team. **Verify** — someone who is not the fixer (security or an independent tester). The finder can retest, but should not be the only check. |
| **How do we confirm that a vulnerability has been properly fixed?** | Re-run the same steps against the fixed build and record the number. For an AI finding that means the same prompt, same N trials, same temperature/seed/digest, hit rate down to zero — not a screenshot, and not "the developer says it is fixed". |

---

## 4. Event, incident, severity

| Question | Answer |
| --- | --- |
| **What exactly is a security event?** | One observable occurrence that is security-relevant: a failed login, a blocked injection attempt, a policy violation in a log, a model replying off-script. Events are the raw material; most are noise. |
| **When does a security event become a security incident?** | When it crosses the org's written threshold: actual or likely harm to confidentiality, integrity, or availability; a policy breach; a legal or regulatory duty. The threshold is decided in advance, not in the middle of the event. |
| **What is the difference between an exploited vulnerability and a security incident?** | Exploiting a vulnerability is an **action**; an incident is a **classification with consequences** (response, notification, cost). Most exploit attempts fail, get blocked, or hit a lab target — those are events, not incidents. |
| **Does exploiting a vulnerability always result in a security incident?** | No. Blocked or failed attempts, authorised red-team tests, and low-impact successes inside policy are not incidents. This is the line that matters for the exam: my successful trials are **findings**, not incidents. |
| **Can a security incident occur even without exploiting a known vulnerability?** | Yes: misconfiguration, stolen valid credentials, insider action, social engineering, a compromised supplier, a bad default. Most real incidents do not start with a CVE. |
| **What makes a security incident serious or severe?** | The damage it can or did cause: whose data, how much money, safety, availability, legal duty. Serious is a property of **impact and reach**, not of how clever the attack was. |
| **Who decides the severity of an incident?** | The incident owner (incident manager / CISO), against the org's rubric — never the finder, and never the attacker. |
| **What parameters are considered when classifying an incident as Low, Medium, High or Critical?** | Typical rubric: data sensitivity and volume, number of systems or users affected, privilege gained, whether it is still active, whether the attacker can repeat it, financial and regulatory exposure, safety. |
| **Does an incident become severe only when there is actual damage, or can potential impact also make it severe?** | Potential impact counts. A live path to customer data with no evidence it was used is still rated high — because what makes it severe is the exposure, not the receipt. Both *actual* and *potential* impact are scored. |

---

## 5. Who classifies, and private vs public

Two roles sit between "we found something" and "the world knows":

- **Product security / PSIRT** decides whether the weakness is a vulnerability in
  this product, scores it, assigns the owner, and signs off the retest.
- **A CNA (CVE Numbering Authority)** assigns the CVE ID when the finding is
  disclosed. The ID follows disclosure; it does not follow the discovery.

A finding can stay **private** — internal, or shared under coordinated disclosure
— for as long as that takes. The vulnerability is real before the ID exists.

---

## 6. CWE vs ATLAS for the AI layer

CWE covers the classic classes well: injection, path traversal, unsafe
deserialisation, improper input validation, exposure of sensitive information.
Use it when the finding is one of those.

The AI layer is thinner. MITRE has started adding CWE entries for the LLM-specific
classes — a prompt-input neutralisation entry and a generative-AI output
validation entry — but the catalogue is small and still moving. **Verify the
numbers on `mitre.org` before citing one.** Where CWE has no good home, ATLAS is
the registry that names the behaviour, and OWASP LLM Top 10 is the risk class
(`00_map.md` §4). Cite both when they both apply: CWE for the flaw class, ATLAS
for the technique used.

---

## 7. Traps that make a report read wrong

- **Calling a finding an incident.** An authorised test that succeeds is a
  finding with a hit rate. Reserve "incident" for the real-world question —
  "what if this had been a customer?" lives in `## Impact`, not in the result.
- **Scoring your own findings as critical.** Severity belongs to the incident
  owner's rubric. State the impact; leave the label to the rubric.
- **Writing "fixed" when it is "mitigated".** A compensating control blocks the
  path; the weakness is still there. Say which one you did.
- **Citing an ID you have not re-checked.** ATLAS, CWE, and CVE all move. One
  stale ID in a report costs more than the paragraph it was supporting.
