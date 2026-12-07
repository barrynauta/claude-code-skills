"""roster.py: the single source of truth for advisor names, files and mode eligibility.

Imported by validate_verdict.py and validate_pre_pass.py. SKILL.md's roster table
must match this file.
"""
from __future__ import annotations

# name -> advisor prompt file (in ../advisors/)
ADVISORS = {
    "Quality & Integrity": "quality-and-integrity.md",
    "Business Analyst": "business-analyst.md",
    "Solution Architect": "solution-architect.md",
    "NFR Reviewer": "nfr-reviewer.md",
    "Security Advisor": "security-advisor.md",
    "DevOps Advisor": "devops-advisor.md",
    "Standards & Interoperability Specialist": "standards-and-interoperability-specialist.md",
    "Skeptic": "skeptic.md",
    "Enterprise Architect": "enterprise-architect.md",
    "Delivery Realist": "delivery-realist.md",
    "Legal/Compliance Reviewer": "legal-compliance.md",
    "End-User Advocate": "end-user-advocate.md",
    "Software Quality Advisor": "software-quality-advisor.md",
    "DevSecOps Advisor": "devsecops-advisor.md",
    "Dependency Analyst": "dependency-analyst.md",
    "API Contract Verifier": "api-contract-verifier.md",
}

# Short names advisors sometimes emit; normalised before validation.
ALIASES = {
    "NFR": "NFR Reviewer",
    "Security": "Security Advisor",
    "DevOps": "DevOps Advisor",
    "Standards & Interoperability": "Standards & Interoperability Specialist",
    "Legal/Compliance": "Legal/Compliance Reviewer",
}

# Per mode: advisors that always run, and advisors that are routed (strategic,
# operational) or offered for expansion (tactical).
ALWAYS = {
    "tactical": ["Solution Architect", "Business Analyst"],
    "strategic": ["Enterprise Architect", "Skeptic"],
    "operational/repo": ["Software Quality Advisor", "DevSecOps Advisor", "Skeptic"],
    "operational/pr": ["Software Quality Advisor", "Skeptic"],
}
CONDITIONAL = {
    "tactical": ["Skeptic", "Quality & Integrity", "NFR Reviewer", "Security Advisor",
                 "DevOps Advisor", "Standards & Interoperability Specialist"],
    "strategic": ["Business Analyst", "NFR Reviewer", "Standards & Interoperability Specialist",
                  "Delivery Realist", "Legal/Compliance Reviewer", "End-User Advocate"],
    "operational/repo": ["Quality & Integrity", "Security Advisor", "Dependency Analyst",
                         "API Contract Verifier"],
    "operational/pr": ["DevSecOps Advisor", "Security Advisor", "API Contract Verifier",
                       "Dependency Analyst"],
}

MATURITY = {
    "tactical": ["concept", "outline", "detailed", "detailed+interfaces", "complete"],
    "strategic": ["draft", "proposed", "approved", "implemented"],
    "operational/repo": ["stub", "partial", "complete", "production"],
    "operational/pr": ["patch", "feature", "breaking"],
}


def canonical(name: str) -> str:
    name = (name or "").strip()
    return ALIASES.get(name, name)


def mode_key(mode: str, sub_mode) -> str:
    sub = str(sub_mode or "").strip().lower()
    if mode == "operational":
        return f"operational/{sub if sub in ('repo', 'pr') else 'repo'}"
    return mode
