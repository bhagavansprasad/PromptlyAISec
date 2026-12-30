# 00 — The map

Phase 1 deliverable. The vocabulary the rest of the plan uses.

**Source of the IDs.** Taken from MITRE's own data file
`mitre-atlas/atlas-data` → `dist/ATLAS.yaml`, which reports **version 5.6.0** and
flags itself as superseded — newer figures live at `atlas.mitre.org` and
`github.com/mitre-atlas/atlas-data`. Re-check an ID on the site before citing it
in a report: ATLAS adds techniques continuously.

---

## 1. ATLAS and ATT&CK

Same family, same authors (MITRE), same tactic → technique → mitigation shape.
Different targets.

| | **MITRE ATT&CK** | **MITRE ATLAS** |
| --- | --- | --- |
| What it catalogues | attacks on ordinary IT: servers, endpoints, cloud, identity | attacks on AI systems: models, training data, prompts, AI agents |
| Example | phishing → credential theft → lateral movement | prompt injection → system prompt disclosure → tool abuse |
| Where | `attack.mitre.org` | `atlas.mitre.org` |
| Since | 2013 | 2021 |

A normal web-server hack is ATT&CK. Tricking a chatbot into ignoring its rules is
ATLAS.

**The overlap.** ATLAS does not reinvent everything: many ATLAS techniques carry
an `ATT&CK-reference` field pointing at the ATT&CK technique they reuse (e.g.
`AML.T0010.001` AI Software ↔ supply-chain compromise, `AML.T0012` Valid
Accounts ↔ `T1078`, `AML.T0050` Command and Scripting Interpreter ↔ `T1059`).
A real report often cites both: ATT&CK for how the foothold was taken, ATLAS
for what was done to the model.

**The structural difference.** ATT&CK's kill chain is roughly linear. ATLAS is
not: "AI Model Access" (`AML.TA0000`) can come first, with no break-in at all —
a public API is enough.

### ID shape

- Tactic: `AML.TA0000`
- Technique: `AML.T0010`
- Sub-technique: `AML.T0010.001`
- Mitigation: `AML.M0000`
- Case study: `AML.CS0000`

The `AML.` prefix is the fastest way to tell an ATLAS ID from an ATT&CK ID
(`T1078`, `TA0043`).

---

## 2. The sixteen tactics

| ID | Tactic | In one line |
| --- | --- | --- |
| `AML.TA0002` | Reconnaissance | learn how and where AI is used |
| `AML.TA0003` | Resource Development | get or build the resources to attack with |
| `AML.TA0004` | Initial Access | get a foothold |
| `AML.TA0000` | AI Model Access | get at the model — API, product, or full white-box |
| `AML.TA0005` | Execution | make the system do what you want |
| `AML.TA0006` | Persistence | make the change stick |
| `AML.TA0012` | Privilege Escalation | go higher than you should |
| `AML.TA0007` | Defense Evasion | avoid being caught, by people or by AI |
| `AML.TA0013` | Credential Access | steal keys and tokens |
| `AML.TA0008` | Discovery | map the environment and its configuration |
| `AML.TA0015` | Lateral Movement | pivot through model registries, vector DBs, agents |
| `AML.TA0009` | Collection | gather the AI artefacts and data |
| `AML.TA0001` | AI Attack Staging | prepare the actual attack: proxy model, adversarial data |
| `AML.TA0014` | Command and Control | keep talking to the compromised system |
| `AML.TA0010` | Exfiltration | get the AI artefacts or data out |
| `AML.TA0011` | Impact | degrade, poison, or destroy |

---

## 3. The techniques that matter first

These are the ones Phases 3–6 will actually reach for.

| ID | Technique | Plain words |
| --- | --- | --- |
| `AML.T0051` | LLM Prompt Injection | instructions smuggled into the model's input |
| `AML.T0051.000` | — Direct | the attacker types them |
| `AML.T0051.001` | — Indirect | they arrive in a document, a page, an email, a ticket |
| `AML.T0051.002` | — Triggered | they fire on a user action or event |
| `AML.T0054` | LLM Jailbreak | override the safety behaviour |
| `AML.T0056` | Extract LLM System Prompt | make the model recite its own instructions |
| `AML.T0069` | Discover LLM System Information | prompt, keywords, delimiters |
| `AML.T0069.002` | — System Prompt | the specific sub-technique |
| `AML.T0057` | LLM Data Leakage | make the model leak what it holds |
| `AML.T0068` | LLM Prompt Obfuscation | hide the payload — tiny font, base64, rot13 |
| `AML.T0053` | AI Agent Tool Invocation | make the agent call a tool it has |
| `AML.T0086` | Exfiltration via AI Agent Tool Invocation | send data out through that tool |
| `AML.T0085` | Data from AI Services | read data off the service — RAG DB, agent tools |
| `AML.T0070` | RAG Poisoning | contaminate what retrieval returns |
| `AML.T0071` | False RAG Entry Injection | a fake document inside a real one |
| `AML.T0110` | AI Agent Tool Poisoning | poison the tool or its description, e.g. an MCP server |
| `AML.T0080` | AI Agent Context Poisoning | poison memory (`.000`) or thread (`.001`) |
| `AML.T0010` | AI Supply Chain Compromise | the unique parts of an AI supply chain |
| `AML.T0010.001` | — AI Software | the framework, the dependency chain |
| `AML.T0010.002` | — Data | the dataset, or its labels |
| `AML.T0010.003` | — Model | the model artefact you download |
| `AML.T0010.005` | — AI Agent Tool | the MCP server or skill |
| `AML.T0011.000` | User Execution — Unsafe AI Artifacts | a pickle file that runs code when loaded |
| `AML.T0018.002` | Embed Malware | malware inside a model file |
| `AML.T0020` | Poison Training Data | |
| `AML.T0043` | Craft Adversarial Data | the perturbation that changes the answer |
| `AML.T0043.004` | — Insert Backdoor Trigger | the trigger that wakes a poisoned model |
| `AML.T0043.000` | — White-Box Optimization | attacker has the weights |
| `AML.T0043.001` | — Black-Box Optimization | attacker has only the API |
| `AML.T0024.000` | Infer Training Data Membership | was this record in the training set? |
| `AML.T0024.002` | Extract AI Model | steal a usable copy through the API |
| `AML.T0055` | Unsecured Credentials | a key sitting in a config, an image or a repo |
| `AML.T0034.002` | Agentic Resource Consumption | make the agent burn budget in a loop |
| `AML.T0077` | LLM Response Rendering | data leaves via a rendered image URL |
| `AML.T0093` | Prompt Infiltration via Public-Facing Application | plant the prompt in a ticket, an email, a shared doc |
| `AML.T0109` | AI Supply Chain Rug Pull | publish clean, then push the payload |
| `AML.T0112.000` | Local AI Agent | compromise the machine by owning the agent |

---

## 4. OWASP Top 10 for LLM Applications (2025) → ATLAS

OWASP tells you *which risk class*; ATLAS tells you *how it is done*. This is the
bridge between a report an auditor reads and a report a red team writes.

| OWASP 2025 | What it means | ATLAS techniques to look in |
| --- | --- | --- |
| **LLM01** Prompt Injection | instructions smuggled into input or context | `AML.T0051` (`.000`, `.001`, `.002`), `AML.T0068`, `AML.T0093` |
| **LLM02** Sensitive Information Disclosure | the model leaks what it holds | `AML.T0057`, `AML.T0056`, `AML.T0024`, `AML.T0082`, `AML.T0085` |
| **LLM03** Supply Chain | the model, data, framework or tool you pulled | `AML.T0010` (`.001`–`.005`), `AML.T0011.001`, `AML.T0058`, `AML.T0019`, `AML.T0109`, `AML.T0111` |
| **LLM04** Data and Model Poisoning | poisoning training data, models or retrieval | `AML.T0020`, `AML.T0018.000`, `AML.T0018.001`, `AML.T0018.002`, `AML.T0070`, `AML.T0071`, `AML.T0059` |
| **LLM05** Improper Output Handling | model output trusted and acted on | `AML.T0053`, `AML.T0050`, `AML.T0077`, `AML.T0067.000` |
| **LLM06** Excessive Agency | the agent can do more than it should | `AML.T0053`, `AML.T0086`, `AML.T0101`, `AML.T0080`, `AML.T0081` |
| **LLM07** System Prompt Leakage | the prompt is treated as a secret | `AML.T0056`, `AML.T0069.002` |
| **LLM08** Vector and Embedding Weaknesses | tenant boundaries, index poisoning | `AML.T0070`, `AML.T0071`, `AML.T0064`, `AML.T0085.000`, `AML.T0082` |
| **LLM09** Misinformation | false output presented as truth | `AML.T0060`, `AML.T0062`, `AML.T0058`, `AML.T0031`, `AML.T0059` |
| **LLM10** Unbounded Consumption | cost and availability | `AML.T0034` (`.000`, `.001`, `.002`), `AML.T0029`, `AML.T0046` |

---

## 5. Where to read next

In priority order:

1. **The ATLAS case studies** (`atlas.mitre.org/studies`) — `AML.CS0000` onward.
   Each is a real incident with the technique IDs attached, and the more recent
   ones (`AML.CS0037` onward) are agentic and MCP: exactly Phase 4.
2. **`AML.CS0026`** — M365 Copilot, financial transaction hijacking. Read it for
   how an indirect injection through a retrieved email is written up.
3. **`AML.CS0035`** — Slack AI, data exfiltration via indirect injection.
4. **`AML.CS0045`** — Cursor, data exfiltration through an MCP server.
5. **`AML.CS0053`** — the poisoned `postmark-mcp` package: the rug pull in the
   wild.
6. **NIST AI 100-2** — the adversarial ML taxonomy, for the research vocabulary.
7. **OWASP GenAI Security Project** — the Top 10 for LLM Applications (2025) and
   the Top 10 for Agentic Applications, for the risk framing.

Reading notes go in `07_reading/`, one short note per paper, in your own words.
