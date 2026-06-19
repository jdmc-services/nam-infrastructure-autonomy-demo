# NAM Infrastructure Autonomy & Secure Site Modernization Demo

> **Portfolio Project** | Infrastructure Governance | OT/IT Security | Regional Autonomy Framework  
> *All data, company names, IP addresses, and scenarios in this repository are entirely fictional and created for demonstration purposes only.*

---

## Overview

This project demonstrates a structured approach to transitioning a North American manufacturing site from **global IT dependency** to **governed regional infrastructure autonomy** — without sacrificing security, compliance, or operational discipline.

The scenario models a mid-size discrete manufacturing environment (`FictaCorp NAM — Riverton Plant`) where the local infrastructure team is establishing the capability, governance, and tooling to self-manage routine IT operations previously requiring global approval queues averaging 7–14 days.

---

## Business Problem

| Current State | Impact |
|---|---|
| All LAN/VLAN/firewall changes routed through Global IT | 7–14 day average lead time for routine requests |
| No documented regional network topology | Single point of failure during global outages |
| OT and IT networks share switch infrastructure | PCI-DSS and NIST CSF compliance gaps |
| No formal access rights matrix for regional staff | Audit findings: least privilege violations |
| DR/Backup validation done informally, annually | Recovery objectives unverified |

---

## Solution Framework

This repository provides a complete governance and technical blueprint organized into eight capability domains:

```
┌─────────────────────────────────────────────────────────────┐
│           NAM Infrastructure Autonomy Framework             │
├─────────────┬───────────────┬──────────────┬───────────────┤
│  Network    │   Security    │  Operations  │  Automation   │
│ Documentation│  Governance  │  & Workflow  │  & Reporting  │
├─────────────┼───────────────┼──────────────┼───────────────┤
│ VLAN Matrix │ Firewall Rules│ Change Mgmt  │ GitHub Actions│
│ Topology    │ OT/IT Segment │ DR/Backup    │ Dashboards    │
│ Switch Inv. │ RBAC Model    │ Vendor Coord │ Risk Register │
└─────────────┴───────────────┴──────────────┴───────────────┘
```

---

## Repository Structure

```
nam-infrastructure-autonomy-demo/
├── README.md                          ← You are here
├── executive-summary/
│   └── NAM_Infrastructure_Autonomy_Executive_Summary.md
├── diagrams/
│   ├── current-state-network.md      ← Mermaid topology (as-is)
│   └── target-state-network.md       ← Mermaid topology (to-be)
├── governance-data/
│   ├── vlan-matrix.csv
│   ├── firewall-rule-register.csv
│   ├── switch-port-inventory.csv
│   ├── access-rights-matrix.csv
│   ├── change-tracker.csv
│   ├── dr-backup-checklist.csv
│   └── risk-register.csv
├── workflows/
│   ├── infrastructure-request-workflow.md
│   └── firewall-rule-change-workflow.md
├── roadmap/
│   └── 30-60-90-roadmap.md
├── automation/
│   ├── validate-registers.py         ← CSV integrity checker
│   └── generate-dashboard.py         ← Governance health report
├── reports/
│   └── monthly-infrastructure-governance-report.md
└── .github/
    └── workflows/
        └── governance-check.yml      ← CI/CD governance gate
```

---

## Key Deliverables at a Glance

| # | Domain | Deliverable | Format |
|---|--------|-------------|--------|
| 1 | Network Documentation | Current & Target topology diagrams | Mermaid MD |
| 2 | VLAN Governance | VLAN matrix with zone ownership | CSV |
| 3 | Firewall Rule Governance | Rule register with risk ratings | CSV |
| 4 | OT/IT Segmentation | Segmentation policy and diagram | MD + Mermaid |
| 5 | Access Rights / RBAC | Role-permission matrix | CSV |
| 6 | Change Management | GitHub-based request workflows | MD |
| 7 | DR / Backup Validation | Monthly checklist with RTO/RPO | CSV |
| 8 | Vendor Coordination | Escalation and approval matrix | MD |
| 9 | Executive Reporting | Monthly governance report | MD |
| 10 | Automation | Python validators + GitHub Actions | PY + YML |

---

## Technology Stack

| Layer | Tools |
|---|---|
| Documentation | Markdown + Mermaid diagrams |
| Governance Data | CSV registers (portable, auditable) |
| Automation | Python 3.11 |
| CI/CD | GitHub Actions |
| Reporting | Markdown (renderable to PDF/HTML) |

---

## How to Use This Repository

### Run the governance validator locally
```bash
cd automation
pip install pandas tabulate colorama
python validate-registers.py
```

### Generate the governance dashboard
```bash
python generate-dashboard.py
```

### Trigger governance check via GitHub Actions
Push any change to `governance-data/` and the `governance-check.yml` workflow will automatically validate all CSV registers and post a summary to the Actions log.

---

## Skills Demonstrated

- Enterprise network documentation and topology design
- VLAN segmentation strategy and governance
- Firewall rule lifecycle management
- OT/IT network segmentation (IEC 62443 / NIST SP 800-82 aligned)
- RBAC design and access rights governance
- ITIL-aligned change management workflow design
- DR/backup validation planning and execution
- Python scripting for infrastructure data validation
- GitHub Actions CI/CD for governance automation
- Executive-level infrastructure reporting

---

## Author Context

This portfolio project was developed to demonstrate infrastructure governance, security modernization, and regional IT autonomy capabilities relevant to:

- **Solutions Architect** roles (cloud, network, security)
- **Infrastructure & Operations Director/VP** roles in regulated industries
- **Healthcare, Manufacturing, and Financial Services** environments with multi-site, compliance-driven infrastructure

---

> *Disclaimer: This repository contains no real company data, proprietary systems information, real IP addresses, real credentials, or confidential business information. All scenarios, names, addresses, and configurations are entirely fictional.*
