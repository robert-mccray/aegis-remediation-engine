# 🛡️ Aegis: AI-Driven IaC Auto-Remediation Engine

In modern, highly regulated cloud environments, traditional CI/CD security scanning is a bottleneck—it fails the pipeline and forces the developer to manually hunt down the fix. 

**Aegis** is a zero-trust DevSecOps automation pipeline designed to intercept Infrastructure-as-Code (IaC) Pull Requests, detect compliance violations using deterministic scanners, and automatically generate corrected, enterprise-compliant code using a locally hosted Large Language Model.

![Aegis Architecture Diagram](./architecture-diagram.png)

### 📈 Business Impact & DevSecOps ROI
* **Accelerates Developer Velocity:** Instead of just throwing a "build failed" error, Aegis acts as an automated security mentor, providing the exact code fix directly in the Pull Request. Engineers merge faster with zero compliance friction.
* **Deterministic Governance:** AI output is strictly governed. Aegis mathematically verifies the LLM's suggested code against the deterministic scanner to prevent AI hallucinations from breaking production infrastructure.
* **Air-Gapped Data Sovereignty:** Utilizes local LLM inferencing. No proprietary enterprise infrastructure code or network topologies are ever transmitted to public cloud LLM providers, eliminating the risk of "Shadow AI" data exfiltration.

### 🏗️ System Architecture Flow

The pipeline operates on a strict 5-step validation and remediation loop:

1. **The Intercept:** A developer submits a Pull Request containing Terraform (`.tf`) modifications.
2. **The Baseline Scan:** A deterministic scanner (e.g., Checkov, tfsec) evaluates the code against enterprise policies (e.g., forced HTTPS, WORM storage, Least Privilege).
3. **AI Remediation:** If violations are found, the raw code and specific violation IDs are passed to an air-gapped LLM, which is strictly prompted to output corrected code in valid JSON.
4. **The Governance Double-Check:** Aegis mathematically verifies the AI's output to ensure core resource blocks were not deleted or hallucinated.
5. **The Verdict (Human-in-the-Loop):** Aegis does not auto-merge code. It enforces strict change management by posting the compliant code as an actionable PR comment for a Senior Engineer's final approval.

### 🚀 Usage Example

**1. The Vulnerable Input (`bad_infra.tf`)**
A developer attempts to deploy an Azure Storage Account with public access enabled.

**2. The Aegis Intercept**
```bash
$ python aegis.py
🚀 Starting Aegis Remediation Engine...
🔍 [GOVERNANCE] Scanning bad_infra.tf with deterministic ruleset...
⚠️ Found 2 security violations!
🧠 [AI ENGINE] Handing violations to local LLM for remediation...
🛡️ [GOVERNANCE] Verifying AI output integrity...
✅ [SUCCESS] AI Remediation passed governance check.
💾 Saved fix to 'fixed_infra.tf'
```

**3. The Compliant Output**
Aegis automatically corrects the security flags (e.g., setting allow_nested_items_to_be_public = false) and provides a detailed justification directly in the CI/CD pipeline.
