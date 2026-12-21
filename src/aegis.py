"""Local offline validation of proposed changes to two storage settings."""
import argparse
import copy
import json
from pathlib import Path
import hcl2
import requests

RULES = {"allow_nested_items_to_be_public": False, "https_traffic_only_enabled": True}

def parse(text):
    return hcl2.loads(text)

def storage_accounts(doc):
    for resource in doc.get("resource", []):
        for name, config in resource.get("azurerm_storage_account", {}).items():
            yield name, config

def violations(doc):
    accounts = list(storage_accounts(doc))
    if not accounts:
        return ["no storage account found"]
    return [f"{name}.{key}" for name, config in accounts for key, expected in RULES.items() if config.get(key) is not expected]

def run_deterministic_scan(file_path):
    return violations(parse(Path(file_path).read_text(encoding="utf-8")))

def request_ai_remediation(terraform_code, failures):
    """Explicit local model invocation only; caller must validate the response."""
    response = requests.post("http://127.0.0.1:11434/api/generate", json={"model":"llama3:latest","prompt":"Return JSON with fixed_code. Change only the listed storage attributes: "+json.dumps(failures)+"\n"+terraform_code,"format":"json","stream":False}, timeout=60)
    response.raise_for_status()
    result = json.loads(response.json()["response"])
    if not isinstance(result, dict) or not isinstance(result.get("fixed_code"), str):
        raise ValueError("invalid model response")
    return result

def immutable_structure(doc):
    sanitized = copy.deepcopy(doc)
    for _, config in storage_accounts(sanitized):
        for key in RULES:
            config.pop(key, None)
    return sanitized

def run_governance_double_check(original_code, fixed_code):
    try:
        before, after = parse(original_code), parse(fixed_code)
        return bool(violations(before)) and not violations(after) and immutable_structure(before) == immutable_structure(after)
    except Exception:
        return False

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("candidate", type=Path, nargs="?")
    parser.add_argument("--local-model", action="store_true", help="explicit opt-in to local Ollama")
    args = parser.parse_args()
    original = args.original.read_text(encoding="utf-8")
    failures = violations(parse(original))
    if args.local_model:
        candidate = request_ai_remediation(original, failures)["fixed_code"]
    elif args.candidate:
        candidate = args.candidate.read_text(encoding="utf-8")
    else:
        parser.error("provide a candidate or explicitly enable --local-model")
    accepted = run_governance_double_check(original, candidate)
    print(json.dumps({"violations":failures,"accepted_for_human_review":accepted}))
    return 0 if accepted else 1

if __name__ == "__main__":
    raise SystemExit(main())
