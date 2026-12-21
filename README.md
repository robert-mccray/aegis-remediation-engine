# Aegis — IaC remediation validation prototype

A local reference implementation demonstrating a fail-closed review gate for two Azure storage configuration attributes. It parses HCL, detects insecure or missing settings, rejects malformed proposals and compares parsed structure to prevent unrelated changes. It does not apply Terraform or automatically merge code.

## Reproduce

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
python src/aegis.py examples/bad_infra.tf examples/fixed_infra.tf
```

The candidate must disable public nested items and enable HTTPS-only traffic, while leaving all unrelated parsed structure unchanged. An optional `--local-model` mode requests a proposal from local Ollama; CI uses deterministic fixtures only.

## Boundaries
This targeted check is not a comprehensive vulnerability scanner, Terraform provider-schema validator or compliance certification. The fixtures demonstrate policy behavior and are not validated live deployments. Before applying, run provider-backed validation, a reviewed plan and a full infrastructure security scan. Human review remains mandatory. Never pass credentials or sensitive topology to model services.
