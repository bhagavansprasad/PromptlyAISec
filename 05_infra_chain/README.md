# 05 — Infrastructure, supply chain and keys

Phase 6. Everything that is not the model.

To cover:

- recon on your own lab only — exposed endpoints, with a written scope statement
  (`AML.T0006`, `AML.T0095`)
- secret baked into a container image layer; secret in git history
  (`AML.T0055`) — `trivy`, `gitleaks`
- a vulnerable pinned dependency (`AML.T0010.001`)
- a model artefact pulled by a moving tag (`AML.T0010.003`, `AML.T0109`)
- safer defaults: `safetensors` over pickle, pinned digest,
  `trust_remote_code` off
- key lifecycle: store in a vault, rotation cadence, on leak → drop and
  regenerate

**Exit criterion:** a checklist, and at least one own-lab finding per item.
