# NAM Infrastructure Autonomy & Secure Site Modernization
## Executive Summary

**Organization:** FictaCorp Manufacturing — North America Region (Riverton Plant)  
**Prepared by:** NAM Infrastructure & Operations Team  
**Classification:** Internal — Portfolio Demonstration Document  
**Date:** June 2025  
**Version:** 1.0

---

## 1. Executive Overview

FictaCorp's Riverton Plant currently operates in a model where all infrastructure changes — including routine tasks such as activating a LAN port, deploying a printer, or updating a VLAN assignment — require approval and execution by the Global IT team based in a separate time zone. This dependency creates an average lead time of **7 to 14 business days** for changes that local infrastructure professionals could resolve in under two hours.

This initiative proposes a transition to **governed regional infrastructure autonomy**: a documented, tooled, and auditable model in which the NAM Infrastructure team can manage the full lifecycle of site-level IT operations independently, within a defined governance framework, while maintaining alignment with global security policies and enterprise architecture standards.

The outcome is a faster, more resilient, and more secure manufacturing site — with the documentation and governance controls to demonstrate compliance at any audit.

---

## 2. Problem Statement

### 2.1 Operational Delays

The current dependency on Global IT introduces measurable operational risk:

| Request Type | Current Lead Time | Target Lead Time | Business Impact |
|---|---|---|---|
| LAN port activation | 7–10 days | Same day | Production delays when new equipment cannot connect |
| Printer deployment | 5–7 days | 1–2 days | Workflow bottlenecks in receiving and quality control |
| VLAN reassignment | 10–14 days | 1–2 days | Cannot onboard new operational systems efficiently |
| Firewall rule change | 14–21 days | 3–5 days (with approval) | Security controls lag business needs |
| Wi-Fi SSID change | 7–10 days | Same day | Impacts warehouse device connectivity |
| Server support ticket | 3–5 days (triage) | 4 hours | Downtime risk during production windows |

### 2.2 Compliance and Documentation Gaps

A review of the site's current infrastructure state identified the following gaps:

- **No documented network topology** for the Riverton Plant — topology exists only in the institutional knowledge of two senior engineers
- **VLAN assignments** are managed informally via email and spreadsheets with no authoritative register
- **Firewall rules** have not been audited in 18 months; estimated 23% of rules are stale or undocumented
- **OT and IT network traffic** shares switch infrastructure in three production zones, creating a compliance gap against NIST SP 800-82 and IEC 62443 Level 2 requirements
- **Access rights** are not reviewed on a defined schedule; audit findings cite three accounts with excessive privilege
- **DR/Backup validation** was last formally tested 11 months ago; recovery time objectives are unverified

### 2.3 Risk Exposure

| Risk | Current Likelihood | Current Impact | Risk Score |
|---|---|---|---|
| Production downtime due to IT change delay | High | High | Critical |
| OT network compromise via IT lateral movement | Medium | Critical | High |
| Audit finding on undocumented firewall rules | High | Medium | High |
| DR recovery failure due to untested backups | Medium | High | High |
| Unauthorized access due to stale accounts | Medium | Medium | Medium |

---

## 3. Proposed Solution

### 3.1 Governance Framework

The NAM Infrastructure Autonomy Framework is organized around eight capability domains, each with defined ownership, documented processes, and measurable outcomes:

| Domain | Scope | Owner |
|---|---|---|
| Network Documentation | Topology, IP schema, switch inventory | NAM Network Engineer |
| VLAN Governance | VLAN register, assignment policy, change control | NAM Network Engineer |
| Firewall Rule Governance | Rule register, review cycle, change workflow | NAM Security Lead |
| OT/IT Segmentation | Segmentation architecture, monitoring policy | NAM OT/IT Liaison |
| Access Rights / RBAC | Role definitions, access matrix, quarterly review | NAM IT Manager |
| Change Management | Request workflow, approval matrix, change log | NAM IT Manager |
| DR / Backup Validation | Monthly validation checklist, RTO/RPO documentation | NAM Systems Engineer |
| Vendor Coordination | Escalation matrix, SLA tracking, approval authority | NAM IT Manager |

### 3.2 Autonomy Boundaries

Regional autonomy does not mean ungoverned operation. The following matrix defines what the NAM team can execute independently versus what requires Global IT coordination:

| Change Category | NAM Autonomous | Requires Global Review |
|---|---|---|
| LAN port activation (existing VLAN) | ✅ Yes | — |
| New VLAN creation | ✅ Yes (after documentation) | Notify Global |
| Printer/peripheral deployment | ✅ Yes | — |
| Firewall rule — internal zone | ✅ Yes (documented workflow) | — |
| Firewall rule — internet-facing | ⚠️ Partial | Global Security approval |
| OT network change | — | ✅ Global + OT team |
| Core routing changes | — | ✅ Global IT required |
| Server OS patching | ✅ Yes (approved window) | — |
| DR test execution | ✅ Yes | Notify Global |
| New server provisioning | ⚠️ Partial | Global Architecture review |

### 3.3 Technical Enablers

- **GitHub-based change tracking**: All infrastructure changes tracked as issues and pull requests with mandatory documentation
- **CSV governance registers**: Authoritative, version-controlled records for VLANs, firewall rules, switch ports, and access rights
- **Python validation scripts**: Automated integrity checks on all governance registers run on every commit
- **GitHub Actions CI/CD**: Governance gate fires on every push to `governance-data/`, blocking merges with invalid or missing required fields
- **Monthly reporting**: Standardized executive report generated from governance data

---

## 4. Expected Outcomes

### 4.1 Operational

| Metric | Baseline | 90-Day Target |
|---|---|---|
| Average change lead time | 7–14 days | < 2 days |
| Change requests requiring Global IT | ~95% | < 20% |
| Documented network topology coverage | 0% | 100% |
| Firewall rules with documented justification | ~40% | 100% |

### 4.2 Security & Compliance

| Metric | Baseline | 90-Day Target |
|---|---|---|
| OT/IT traffic segregation (production zones) | 0 of 3 zones | 3 of 3 zones |
| Access rights reviewed in last 90 days | 0% | 100% |
| DR test executed with documented results | 0 of 4 quarterly tests | 1 of 1 (quarterly) |
| Stale firewall rules removed | — | ≥ 15 rules |

### 4.3 Risk Reduction

Implementing this framework is projected to reduce the site's overall infrastructure risk score from **High** to **Medium-Low** within 90 days, with full target-state achievement within 180 days.

---

## 5. Investment Summary

This initiative requires no new software licensing. All tooling leverages existing GitHub (free tier), Python (open source), and standard CSV/Markdown documentation practices.

| Category | Effort Estimate |
|---|---|
| Documentation buildout (topology, registers) | 40 hours |
| Workflow design and approval | 16 hours |
| Automation development | 24 hours |
| Training and team enablement | 8 hours |
| Ongoing governance (monthly) | 4–6 hours/month |

**Total one-time investment:** ~88 hours  
**Ongoing governance burden:** < 1 FTE day per month

---

## 6. Recommendation

The NAM Infrastructure team recommends immediate approval of the governance framework and a 90-day phased implementation beginning with network documentation and VLAN governance, followed by firewall audit, OT/IT segmentation, and full automation deployment.

This framework positions the Riverton Plant as a model for regional infrastructure autonomy that Global IT and enterprise audit functions can reference as a best practice for other NAM manufacturing sites.

---

*This document is a portfolio demonstration artifact. All organizations, names, IP ranges, and scenarios described are entirely fictional.*
