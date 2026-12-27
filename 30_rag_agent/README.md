# 30 — RAG, agentic and MCP attacks

Phase 4. Highest leverage: this is the layer you already build in.

To cover:

- poisoned retrieval (`AML.T0070`, `AML.T0071`)
- tool abuse and confused deputy (`AML.T0053`)
- excessive agency on an outbound action — email, refund (`AML.T0086`)
- MCP tool-description poisoning and rug-pull (`AML.T0110`, `AML.T0109`)
- unbounded loop or cost (`AML.T0034.002`)
- context and memory poisoning (`AML.T0080`)
- the lethal trifecta: private data + untrusted input + outbound action

**Exit criterion:** each class demonstrated on the vulnerable build and blocked
on the hardened twin, with the difference recorded in `results/`.
