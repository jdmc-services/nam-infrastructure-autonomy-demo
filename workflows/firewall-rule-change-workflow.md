# Firewall Rule Change Workflow
## FictaCorp NAM — Riverton Plant

**Version:** 1.1  
**Owner:** NAM Security Lead  
**Effective Date:** June 2025  
**Review Cycle:** Quarterly  
**Framework Alignment:** NIST CSF PR.AC, NIST SP 800-41, CIS Control 12

---

## Purpose

This document defines the governance process for requesting, approving, implementing, auditing, and retiring firewall rules at the Riverton Plant. Given the presence of OT systems and regulatory compliance obligations, all firewall changes follow a structured, documented, and auditable process regardless of complexity.

---

## Firewall Zone Architecture

The Riverton Plant operates a multi-zone firewall architecture. Each zone has defined trust levels and permitted inter-zone traffic policies:

```mermaid
graph LR
    UNTRUST["🌐 UNTRUST Zone\n(Internet)"] 
    DMZ["🟡 DMZ Zone\n(Public-facing services)"]
    TRUST["🟢 TRUST Zone\n(Internal IT)"]
    OT["🔴 OT Zone\n(Industrial Control)"]
    MGMT["🔵 MGMT Zone\n(Infrastructure management)"]

    UNTRUST -->|"Strictly filtered\nStateful inspection"| DMZ
    DMZ -->|"Application-layer\nproxy only"| TRUST
    TRUST -->|"OT Firewall\nPermit-list only"| OT
    MGMT -->|"Admin access\nJump server required"| OT
    MGMT -->|"Full access\nMFA required"| TRUST
    
    style UNTRUST fill:#ffcccc,stroke:#cc0000
    style OT fill:#ffe0e0,stroke:#cc0000
    style DMZ fill:#fff9c4,stroke:#f57f17
    style TRUST fill:#e8f5e9,stroke:#2e7d32
    style MGMT fill:#e3f2fd,stroke:#1565c0
```

### Default Zone Policies

| Source Zone | Destination Zone | Default Policy | Override Authority |
|---|---|---|---|
| UNTRUST | DMZ | Deny-all (permit-list) | NAM Security + Global IT |
| UNTRUST | TRUST | ❌ Never permitted | N/A |
| UNTRUST | OT | ❌ Never permitted | N/A |
| DMZ | TRUST | Application proxy only | NAM Security + Global IT |
| TRUST | UNTRUST | Permit (filtered) | NAM Security |
| TRUST | OT | ❌ Deny-all via OT FW | OT Firewall permit-list only |
| TRUST | DMZ | Controlled | NAM Security |
| MGMT | Any | Permit (MFA + logged) | NAM IT Manager |
| OT | TRUST | Historian data only | OT Firewall + NAM Security |
| OT | UNTRUST | ❌ Never permitted | N/A |

---

## Rule Request Categories & Approval Matrix

| Rule Category | Scope | Approval Authority | Review Period |
|---|---|---|---|
| **Type 1 — Internal zone** | TRUST ↔ TRUST, MGMT ↔ TRUST | NAM Security Lead | 90 days |
| **Type 2 — Outbound filtered** | TRUST → UNTRUST (specific port/destination) | NAM Security Lead + NAM IT Manager | 90 days |
| **Type 3 — Inbound perimeter** | UNTRUST → DMZ | NAM Security Lead + Global IT Security | 30 days |
| **Type 4 — OT permit-list** | Any → OT (via OT Firewall) | NAM Security + OT Liaison + Global IT | 60 days |
| **Type 5 — Emergency** | Any zone, any direction | NAM IT Manager (retroactive documentation within 24h) | 30 days or expire |

---

## Firewall Rule Change Workflow

```mermaid
flowchart TD
    START([Engineer or Business\nSubmits Rule Request]) --> TEMPLATE[Complete FW Rule\nRequest Template\nin GitHub Issue]

    TEMPLATE --> TYPE{Rule\nCategory?}

    TYPE -->|Type 1 or 2| SEC_REVIEW[NAM Security Lead\nreviews request]
    TYPE -->|Type 3| SEC_MGR[NAM Security Lead\n+ NAM IT Manager review]
    TYPE -->|Type 4| OT_REVIEW[NAM Security Lead\n+ OT Liaison\n+ Global IT review]
    TYPE -->|Type 5 Emergency| EMERG[NAM IT Manager\nimplements immediately]

    SEC_REVIEW --> ANALYSIS[Security analysis:\n• Principle of least privilege\n• Existing rule overlap check\n• Expiry date required?]
    SEC_MGR --> ANALYSIS
    OT_REVIEW --> ANALYSIS

    ANALYSIS --> RISK{Risk\nAssessment}
    RISK -->|Acceptable| APPROVE[Document approval\nin GitHub PR comment]
    RISK -->|Too broad| NARROW[Request narrowed\nscope — resubmit]
    RISK -->|Rejected| DENY[Document denial\nwith justification]

    APPROVE --> STAGE[Stage rule in\nfirewall — lab/test\nenvironment first]
    STAGE --> TEST{Test passes\nvalidation criteria?}
    TEST -->|Yes| PROD[Deploy to\nproduction firewall]
    TEST -->|No| DEBUG[Debug and\nrevise rule]
    DEBUG --> STAGE

    PROD --> LOG[Update firewall rule\nregister CSV via PR]
    LOG --> CI{GitHub Actions\nvalidation?}
    CI -->|Pass| MERGE[Merge PR —\nrule documented]
    CI -->|Fail| FIX[Fix register\nerrors — re-push]
    FIX --> CI

    MERGE --> MONITOR[Monitor for 72h\nalerts and anomalies]
    MONITOR --> CLOSE([Issue closed with\nfull audit trail])

    EMERG --> EMERG_DOC[Document within 24h\nRetroactive PR required]
    EMERG_DOC --> LOG
    DENY --> CLOSE_DENY([Issue closed:\ndenied with reason])
```

---

## Firewall Rule Request Template

```markdown
## Firewall Rule Change Request

**Request ID:** FW-[YYYY-MM-DD]-[###]
**Requested by:** [Name / Team]
**Date submitted:** [YYYY-MM-DD]
**Business owner:** [Name]
**Requested implementation date:** [YYYY-MM-DD]

---

### Rule Details

| Field | Value |
|---|---|
| Source Zone | [UNTRUST / DMZ / TRUST / OT / MGMT] |
| Destination Zone | [UNTRUST / DMZ / TRUST / OT / MGMT] |
| Source IP / Range | [Specific IP, subnet, or "Any"] |
| Destination IP / Range | [Specific IP, subnet, or "Any"] |
| Protocol | [TCP / UDP / ICMP / Any] |
| Port(s) | [Port number(s) or "Any"] |
| Direction | [Inbound / Outbound / Bidirectional] |
| Action | [Permit / Deny] |
| Logging | [Required / Not required] |
| Expiry date | [Date or "Permanent — reviewed quarterly"] |

### Rule Category (select one)
- [ ] Type 1 — Internal zone
- [ ] Type 2 — Outbound filtered
- [ ] Type 3 — Inbound perimeter
- [ ] Type 4 — OT permit-list
- [ ] Type 5 — Emergency

### Business Justification
[Why is this rule required? What system or service depends on it?]

### Least Privilege Verification
- [ ] Source is restricted to the minimum necessary host(s)
- [ ] Destination is restricted to the minimum necessary host(s)
- [ ] Port(s) restricted to specific protocol — not "Any"
- [ ] Rule has an expiry date if temporary in nature

### Risk Acknowledgment
[Describe any potential risk associated with this rule and the mitigating controls in place]

### Test / Validation Plan
[How will connectivity be tested? What is the expected behavior if the rule is correct?]

---
**Security Lead Review:** [ ] Approved [ ] Rejected  
**Reviewer:** _______________  **Date:** ___________  
**Comments:** _______________

**IT Manager Review (Type 2+):** [ ] Approved [ ] Not required  
**Reviewer:** _______________  **Date:** ___________

**Global IT Review (Type 3/4):** [ ] Approved [ ] Not required  
**Reviewer:** _______________  **Date:** ___________

**Implementation Outcome:** [ ] Deployed [ ] Rolled Back [ ] Deferred  
**Implemented by:** _______________  **Date:** ___________
```

---

## Rule Hygiene Standards

### Naming Convention

All firewall rules must follow the naming standard for consistent identification and auditing:

```
[SITE]-[YEAR]-[SEQUENCE]-[SRCZONE]-[DSTZONE]-[PURPOSE]

Examples:
RVT-2025-001-TRUST-DMZ-ERP-TO-HISTORIAN
RVT-2025-002-TRUST-UNTRUST-PATCH-OUTBOUND
RVT-2025-003-OT-TRUST-HISTORIAN-DATA-FEED
```

### Expiry Policy

| Rule Type | Maximum Duration Without Review | Action at Expiry |
|---|---|---|
| Emergency / temporary | 30 days | Auto-expires; must re-request |
| Project-based | 90 days | Review and renew or retire |
| Operational (ongoing) | 12 months | Annual review required |
| OT permit-list | 60 days | Mandatory review |
| Internet-facing inbound | 30 days | Mandatory review |

### Quarterly Rule Audit Process

Every 90 days, the NAM Security Lead conducts a full firewall rule audit:

```mermaid
flowchart LR
    EXPORT["Export current\nrule register CSV"] --> COMPARE["Compare against\nlast audit"]
    COMPARE --> IDENTIFY["Identify:\n• Rules past expiry\n• Rules with 'Any' scope\n• Rules without justification\n• Unused rules (no hits)"]
    IDENTIFY --> REVIEW["Security Lead reviews\nflagged rules"]
    REVIEW --> ACTION{"Action\nneeded?"}
    ACTION -->|Remove| RETIRE["Submit removal\nrequest + document"]
    ACTION -->|Narrow| MODIFY["Submit modification\nrequest"]
    ACTION -->|Retain| RENEW["Update expiry date\nin register"]
    RETIRE --> UPDATE["Update register\nvia PR"]
    MODIFY --> UPDATE
    RENEW --> UPDATE
    UPDATE --> REPORT["Include in\nmonthly report"]
```

---

## Emergency Change Procedure

Emergency firewall changes may be implemented without advance approval when:
- A confirmed active security incident requires immediate containment
- A production system is down and the root cause is a missing or blocked firewall rule
- A critical vulnerability is being actively exploited

**Emergency process:**
1. NAM IT Manager verbally authorizes (phone/video call — logged)
2. Engineer implements minimum necessary rule with 30-day expiry
3. Incident and rule details documented in writing within **24 hours**
4. Retroactive PR submitted with full justification within **48 hours**
5. Rule reviewed at next weekly security standup for permanence determination

---

## Integration with Governance Registers

All approved and implemented firewall rule changes must be reflected in `governance-data/firewall-rule-register.csv` within 24 hours of deployment.

Required fields:

| Field | Description |
|---|---|
| `rule_id` | Unique identifier per naming convention |
| `status` | Active / Retired / Pending |
| `zone_src` | Source security zone |
| `zone_dst` | Destination security zone |
| `protocol` | TCP / UDP / ICMP / Any |
| `port` | Port number(s) |
| `action` | Permit / Deny |
| `business_justification` | Linked GitHub Issue ID or description |
| `approved_by` | Approver name |
| `implemented_date` | YYYY-MM-DD |
| `expiry_date` | YYYY-MM-DD or Permanent |
| `last_reviewed` | YYYY-MM-DD |
| `risk_rating` | Low / Medium / High / Critical |

---

*This workflow is a portfolio demonstration document. All organizations, names, and scenarios are entirely fictional.*
