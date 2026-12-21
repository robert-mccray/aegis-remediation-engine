# ADR 001: Model output is an untrusted proposal

**Status:** Prototype. Parse proposed HCL and require only explicit policy changes, preserve unrelated structure, fail closed on malformed input. CI never invokes a model or applies infrastructure. The two-rule check cannot replace full provider-aware validation, security scanning or human review.
