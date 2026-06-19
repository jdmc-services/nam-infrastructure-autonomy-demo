# Infrastructure Request Workflow
## FictaCorp NAM — Riverton Plant

**Version:** 1.2  
**Owner:** NAM IT Manager  
**Effective Date:** June 2025  
**Review Cycle:** Quarterly

---

## Purpose

This workflow defines the end-to-end process for submitting, approving, implementing, and documenting routine infrastructure change requests within the NAM region. It replaces the prior dependency on Global IT for all changes and establishes the NAM team's right to operate autonomously within defined governance boundaries.

---

## Scope

This workflow applies to the following change categories managed under NAM autonomy:

| Category | Examples |
|---|---|
| **LAN Port Management** | Activate, deactivate, reassign VLAN on switch port |
| **Printer Deployment** | Add, relocate, or retire network printers |
| **VLAN Management** | Create new VLANs, update VLAN names, reassign devices |
| **Wireless Changes** | SSID updates, AP configuration, VLAN bridge changes |
| **Server Support** | OS patching, service restarts, disk expansion, user access |
| **Backup Operations** | Scheduled restore tests, backup policy changes |
| **Network Documentation** | Topology updates, register corrections |
| **Vendor Coordination** | ISP circuit tickets, hardware vendor support |

> **Out of scope for this workflow:** OT network changes, internet-facing firewall rules, core routing changes, and new server provisioning — these require Global IT coordination (see Escalation Matrix).

---

## Approval Authority Matrix

| Change Risk Level | Definition | Approval Required | Target Turnaround |
|---|---|---|---|
| **Low** | Routine, reversible, well-documented | NAM Engineer (self-approved with documentation) | Same day |
| **Medium** | Configuration change, moderate impact | NAM IT Manager | 1 business day |
| **High** | Service impact possible, affects multiple users | NAM IT Manager + Site Director | 2 business days |
| **Critical** | Production risk, OT involvement, or security scope | NAM IT Manager + Global IT + CISO notify | Coordinated window |

### Risk Level Classification Guide

| Factor | Low | Medium | High | Critical |
|---|---|---|---|---|
| Users affected | < 5 | 5–25 | 25–100 | > 100 or production |
| Reversible within 15 min? | Yes | Yes | Partially | No |
| Involves OT systems? | No | No | Possibly | Yes |
| Outside business hours required? | No | Possibly | Yes | Yes |
| Firewall rule change? | No | Internal only | Multiple zones | Internet-facing |

---

## Workflow — Standard Change (Low / Medium)

```mermaid
flowchart TD
    START([Engineer identifies\nchange need]) --> CLASSIFY{Classify\nrisk level}
    
    CLASSIFY -->|Low| SELF_DOC[Engineer documents\nchange in GitHub Issue\nusing standard template]
    CLASSIFY -->|Medium| MGR_REQ[Engineer submits\nGitHub Issue + notifies\nNAM IT Manager]
    CLASSIFY -->|High| HIGH_PATH[See High-Risk\nWorkflow below]
    CLASSIFY -->|Critical| ESC[Escalate to\nGlobal IT — Stop]

    SELF_DOC --> IMPLEMENT_L[Implement change\nin approved window]
    MGR_REQ --> MGR_REVIEW{Manager\nreview}
    MGR_REVIEW -->|Approved| IMPLEMENT_M[Implement change\nin approved window]
    MGR_REVIEW -->|Rejected| REVISE[Revise and resubmit]
    REVISE --> MGR_REQ

    IMPLEMENT_L --> UPDATE_REG[Update governance\nregister CSV via PR]
    IMPLEMENT_M --> UPDATE_REG
    
    UPDATE_REG --> CI_CHECK{GitHub Actions\nvalidation passes?}
    CI_CHECK -->|Yes| PR_MERGE[Merge PR — change\nrecorded and auditable]
    CI_CHECK -->|No| FIX[Fix validation errors\nand re-push]
    FIX --> CI_CHECK

    PR_MERGE --> VERIFY[Engineer verifies\nchange in production]
    VERIFY --> CLOSE([Close GitHub Issue\nwith outcome documented])
```

---

## Workflow — High-Risk Change

```mermaid
flowchart TD
    START([High-Risk Change\nIdentified]) --> PLAN[Engineer prepares:\n1. Change plan\n2. Rollback plan\n3. Test criteria\n4. Impacted systems list]
    
    PLAN --> MGR_APPR[NAM IT Manager\nreviews and approves plan]
    MGR_APPR --> DIR_APPR[Site Director\nnotified and concurs]
    DIR_APPR --> GLOBAL_NOTIFY[Global IT notified\n48 hours in advance]
    GLOBAL_NOTIFY --> WINDOW[Schedule maintenance\nwindow — off-hours]
    WINDOW --> STANDBY[Rollback engineer\non standby]
    STANDBY --> EXECUTE[Execute change]
    EXECUTE --> TEST{Pass test\ncriteria?}
    TEST -->|Yes| DOCUMENT[Document outcome\nUpdate all registers]
    TEST -->|No| ROLLBACK[Execute rollback\nDocument failure]
    ROLLBACK --> RCA[Root cause analysis\nwithin 24 hours]
    DOCUMENT --> CLOSE([Close with\nfull audit trail])
    RCA --> CLOSE
```

---

## GitHub Issue Template — Infrastructure Change Request

When opening a new infrastructure change request, use this template:

```markdown
## Infrastructure Change Request

**Request ID:** CHG-[YYYY-MM-DD]-[###]
**Requested by:** [Name]
**Date:** [YYYY-MM-DD]
**Target completion:** [YYYY-MM-DD]

---

### Change Summary
[One-sentence description of the change]

### Change Category
- [ ] LAN Port Management
- [ ] Printer Deployment
- [ ] VLAN Management
- [ ] Wireless Change
- [ ] Server Support
- [ ] Backup Operation
- [ ] Network Documentation
- [ ] Vendor Coordination
- [ ] Other: ___________

### Risk Level
- [ ] Low — Self-approved, documented
- [ ] Medium — Manager approval required
- [ ] High — Manager + Director approval required

### Detailed Description
[Full description of the change, affected systems, and expected outcome]

### Justification / Business Need
[Why is this change needed? What problem does it solve?]

### Impacted Systems / Users
- Systems: [list]
- Estimated users affected: [number]
- Production impact: Yes / No

### Implementation Steps
1. 
2. 
3. 

### Rollback Plan
[Steps to reverse the change if something goes wrong]

### Test / Validation Criteria
[How will you confirm the change was successful?]

### Governance Register Update Required
- [ ] VLAN matrix (governance-data/vlan-matrix.csv)
- [ ] Switch port inventory (governance-data/switch-port-inventory.csv)
- [ ] Firewall rule register (governance-data/firewall-rule-register.csv)
- [ ] Access rights matrix (governance-data/access-rights-matrix.csv)
- [ ] Change tracker (governance-data/change-tracker.csv)
- [ ] No register update required

---
**Approval (Manager):** [ ] Approved [ ] Rejected  
**Approver:** _______________  **Date:** ___________

**Outcome:** [ ] Successful [ ] Rolled Back [ ] Partial  
**Completed by:** _______________  **Date:** ___________
```

---

## Vendor Coordination Procedures

When a change requires external vendor involvement:

| Vendor Type | Coordination Lead | Required Documentation | Escalation Path |
|---|---|---|---|
| ISP / Carrier | NAM Network Engineer | Circuit ID, ticket number | NAM IT Manager → Global IT |
| Hardware vendor (warranty) | NAM Systems Engineer | Serial number, support contract | Global IT procurement |
| Software vendor | NAM IT Manager | License info, support ticket | Global IT licensing team |
| OT vendor (PLC/SCADA) | NAM OT/IT Liaison | Asset tag, firmware version | OT team + Global IT + Security |
| Physical security vendor | Site Director | Work order, badge access request | Site Director only |

**Vendor access policy:**
- All external vendor access requires a NAM team member escort or active monitoring
- Remote vendor access must use the site's approved jump server — no direct VPN access to production systems
- Vendor sessions must be logged; session duration recorded in the change tracker

---

## Change Freeze Periods

The following periods are designated **change freeze windows** during which only emergency changes (P1 severity) may be implemented:

| Period | Dates (Annual) | Exception Authority |
|---|---|---|
| Fiscal year-end close | Last 5 business days of fiscal year | Site Director + IT Manager |
| Product launch week | As scheduled by Operations | Site Director |
| Major system upgrade | As scheduled by Global IT | Global IT CTO |
| Holiday blackout | Dec 22 – Jan 2 | NAM IT Manager (emergency only) |

---

## SLA Commitments

| Request Type | Response SLA | Resolution SLA |
|---|---|---|
| P1 — Production down | 30 minutes | 4 hours |
| P2 — Major service degraded | 2 hours | 8 hours |
| P3 — Minor issue, workaround available | 4 hours | 2 business days |
| Standard change request (Low) | Acknowledged same day | Completed within 2 business days |
| Standard change request (Medium) | Reviewed within 1 business day | Completed within 3 business days |

---

*This workflow is a portfolio demonstration document. All organizations, names, and scenarios are entirely fictional.*
