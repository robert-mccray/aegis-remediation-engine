import json
import requests
import logging

# Configure enterprise-grade logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - [%(levelname)s] - %(message)s'
)

# Replace your print statements like this:
# print("Starting...") -> logging.info("Starting Aegis Remediation Engine...")
# print(" Error") -> logging.error("AI Remediation Failed")

# Configuration
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3:latest"


def run_deterministic_scan(file_path: str) -> list:
    """
    Mocking a tool like Checkov or tfsec.
    In reality, this would execute a subprocess call to the scanner
    """
    print(f" [GOVERNANCE] Scanning {file_path} with deterministic ruleset...")

    # Simulating the output of a security scanner
    mock_violations = [
        {"rule_id": "AZURE_STORAGE_001", "description": "Storage Account allows public access."},
        {"rule_id": "AZURE_STORAGE_002", "description": "Storage Account does not force HTTPS."}
    ]
    return mock_violations

def request_ai_remediation(terraform_code: str, violations: list) -> str:
    """
    Passes the code AND the strict violations to Llama-3
    """
    print(" [AI ENGINE] Handing violations to Llama-3 for remediation...")

    # The senior architect persona
    system_prompt = """

    INSTRUCTIONS:
    1. Anlayze the provided Terraform code.
    2. Fix ONLY the security violations listed. Do NOT change resource names or logic unrelated to security
    3. Outout the result in strict JSON format

    REQUIRED JSON STRUCTURE:
    {
        "fixed_code": "The complete, corrected Terraform code string",
        "explanation": "A concise, professional justification for the changes (max 2 sentences)."
    }

    """

    user_prompt = f"""
    VIOLATIONS FOUND:
    {json.dumps(violations, indent=2)}

    CURRENT TERRAFORM CODE:
    {terraform_code}
    """
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "system": system_prompt,
                "prompt": user_prompt,
                "format": "json",
                "stream": False
            },
            timeout=60
        )
        response.raise_for_status()

        # Parse the JSON response from Llama-3
        ai_response = response.json().get("response", "{}")
        return json.loads(ai_response)
    
    except Exception as e:
        print(f" AI Remediation Failed: {e}")
        return None

    # Ollama integration next step
    return "MOCK_AI_FIXED_TERRAFORM_CODE"

def run_governance_double_check(original_code: str, fixed_code: str) -> bool:
    """
    A simple logic check to ensure the AI actually changed something.
    In production, you would re-run Checkov here.
    """
    print(" [GOVERNANCE] Verifying AI output integrity...")

    if original_code == fixed_code:
        print(" AI returned the exact same code! Remediation failed.")
        return False
    
    if "resource" not in fixed_code:
        print(" AI hallucinated and deleted the resource block!")
        return False
    
    return True

def main():
    print(" Starting Aegis Remediation Engine...\n")
    target_file = "bad_infra.tf"

    #1. Read the developer's PR code
    try:
        with open(target_file, "r") as f:
            raw_code = f.read()
    except FileNotFoundError:
        print(f" Could not find {target_file}. Make sure you created it!")
        return
    
    #2. Baseline Scan
    violations = run_deterministic_scan(target_file)
    if not violations:
        print(" Code is compliant. No action needed.")
        return
    
    print(f" Found {len(violations)} security violations!")

    #3. AI Remediation 
    remediation_result = request_ai_remediation(raw_code, violations)

    if not remediation_result:
        print(" AI failed to produce a valid response.")
        return
    
    fixed_code = remediation_result.get("fixed_code", "")
    explanation = remediation_result.get("explanation", "")

    #4 Governance Double-Check
    is_compliant = run_governance_double_check(raw_code, fixed_code)

    #5 Output for human review
    if is_compliant:
        print("\n [SUCCESS] AI Remediation passed governance check.")
        print("-" * 68)
        print(f" **Aegis Bot Recommendation:**")
        print(f"\"{explanation}\"")
        print("-" * 68)
        print(" **Proposed Code Change:**")
        print(fixed_code)
        print("-" * 60)

        # Optional: Save the fix to a new file to verify it
        with open("fixed_infra.tf", "w") as f:
            f.write(fixed_code)
            print("\n Saved fix to 'fixed_infra.tf'")
    else:
        print("\n [REJECTED] AI Remediation failed governance check. Discarding AI output.")

if __name__ == "__main__":
    main() 