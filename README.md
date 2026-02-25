# 🛡️ Aegis: AI-Driven IaC Auto-Remediation Engine

![Status](https://img.shields.io/badge/Status-Active-success)
![Architecture](https://img.shields.io/badge/Architecture-Event--Driven-blue)
![AI](https://img.shields.io/badge/AI-Llama--3_Local-orange)
![Security](https://img.shields.io/badge/DevSecOps-Shift--Left-purple)

## 📖 Overview
Aegis is a zero-trust DevSecOps automation pipeline designed to intercept Infrastructure-as-Code (IaC) Pull Requests, detect compliance violations, and automatically generate corrected code using a locally hosted Large Language Model. 

Instead of relying on manual security reviews or treating AI as a chatbot, Aegis acts as a deterministic, event-driven policy enforcer. It ensures that cloud infrastructure deployments (like Azure Storage or AWS S3) comply with enterprise security standards (e.g., WORM, forced HTTPS, Least Privilege) before they are ever merged into the main branch.

## ✨ Key Architectural Features

* **Shift-Left Security:** Integrates directly into CI/CD pipelines (GitHub Actions/GitLab CI) to catch misconfigurations at the commit level.
* **Deterministic Governance:** AI output is strictly governed. Aegis relies on deterministic scanners (like Checkov or tfsec) to identify the baseline truth, preventing AI hallucinations from breaking production infrastructure.
* **Air-Gapped AI Orchestration:** Utilizes local LLM inferencing via Llama-3 and Ollama. No proprietary enterprise code or network topologies are ever transmitted to public cloud LLM providers.
* **Human-in-the-Loop (HITL):** Aegis enforces strict change management. It does not auto-merge code; instead, it posts the corrected, compliant Terraform blocks as a PR comment for a Senior Engineer's final approval.

## 🏗️ System Architecture Flow

The pipeline operates on a strict 5-step validation and remediation loop:

1. **The Intercept:** A developer submits a Pull Request containing Terraform (`.tf`) modifications.
2. **The Baseline Scan:** A deterministic scanner (e.g., Checkov) evaluates the code against enterprise policies.
3. **AI Remediation:** If violations are found, the raw code and the specific violation IDs are passed to the air-gapped Llama-3 model, which is strictly prompted to output the corrected code in valid JSON format.
4. **The Governance Double-Check:** Aegis verifies the AI's output mathematically to ensure the core resource blocks were not deleted or hallucinated.
5. **The Verdict:** The compliant code is returned as an actionable PR comment for human review.

## 🛠️ Tech Stack
* **Language:** Python (FastAPI, Logging, Subprocess orchestration)
* **Infrastructure-as-Code:** Terraform (HCL)
* **AI/LLM:** Llama-3 (8B) hosted locally via Ollama
* **Security Scanning:** Checkov / tfsec
* **CI/CD Simulation:** GitHub Actions

## 🚀 Usage Example

### 1. The Vulnerable Input (`bad_infra.tf`)
A developer attempts to deploy an Azure Storage Account with public access enabled and HTTPS disabled.
```terraform
resource "azurerm_storage_account" "example" {
  name                     = "insecurestorageacc"
  resource_group_name      = azurerm_resource_group.example.name
  location                 = azurerm_resource_group.example.location
  account_tier             = "Standard"
  account_replication_type = "LRS"

  allow_nested_items_to_be_public = true 
  enable_https_traffic_only       = false 
}
```
### 2. The Aegis Engine Execution
The pipeline intercepts the file and hands the deterministic violations to the AI Engine.

```Bash
$ python aegis.py

🚀 Starting Aegis Remediation Engine...
🔍 [GOVERNANCE] Scanning bad_infra.tf with deterministic ruleset...
⚠️ Found 2 security violations!
🧠 [AI ENGINE] Handing violations to Llama-3 for remediation...
🛡️ [GOVERNANCE] Verifying AI output integrity...
✅ [SUCCESS] AI Remediation passed governance check.
💾 Saved fix to 'fixed_infra.tf'
```

### 3. The Compliant Output (fixed_infra.tf)
Aegis automatically corrects the security flags and provides a justification for the Pull Request.

```Plaintext
🤖 Aegis Bot Recommendation:
"Enforced HTTPS traffic and disabled public access to align with enterprise zero-trust security best practices."

📝 Proposed Code Change:
resource "azurerm_storage_account" "example" {
  name                     = "insecurestorageacc"
  resource_group_name      = azurerm_resource_group.example.name
  location                 = azurerm_resource_group.example.location
  account_tier             = "Standard"
  account_replication_type = "LRS"

  allow_nested_items_to_be_public = false 
  enable_https_traffic_only       = true 
}
```
