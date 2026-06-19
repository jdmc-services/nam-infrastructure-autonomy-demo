# NAM Infrastructure Autonomy — 30 / 60 / 90 Day Roadmap
## FictaCorp Manufacturing — Riverton Plant

**Owner:** NAM IT Manager  
**Sponsor:** Site Director  
**Start Date:** July 1, 2025  
**Target Completion:** September 30, 2025

---

## Executive Summary

This roadmap outlines the phased implementation of the NAM Infrastructure Autonomy Framework over 90 days. The three phases are sequenced to deliver immediate operational value while building governance maturity progressively:

- **Phase 1 (Days 1–30):** Foundation — documentation, discovery, and quick wins
- **Phase 2 (Days 31–60):** Governance — structured processes, registers, and OT segmentation
- **Phase 3 (Days 61–90):** Automation & Reporting — CI/CD integration, dashboards, and executive visibility

---

## Roadmap Overview

```mermaid
gantt
    title NAM Infrastructure Autonomy — 90-Day Roadmap
    dateFormat  YYYY-MM-DD
    section Phase 1 — Foundation
    Network topology discovery & documentation    :a1, 2025-07-01, 10d
    VLAN audit and register creation              :a2, after a1, 7d
    Switch port inventory                         :a3, 2025-07-05, 10d
    Access rights review and baseline             :a4, 2025-07-10, 8d
    GitHub repository structure setup             :a5, 2025-07-01, 3d
    Workflow documentation (Infra + FW)           :a6, after a5, 7d
    
    section Phase 2 — Governance
    Firewall rule audit (full ruleset)            :b1, 2025-07-31, 14d
    Stale rule retirement (target: 15+ rules)     :b2, after b1, 5d
    OT/IT segmentation — Zone A implementation    :b3, 2025-07-31, 10d
    OT/IT segmentation — Zone B implementation    :b4, after b3, 10d
    DR/Backup validation test (quarterly)         :b5, 2025-08-05, 7d
    Risk register creation and scoring            :b6, 2025-08-01, 5d
    Change management process rollout             :b7, 2025-08-01, 5d
    
    section Phase 3 — Automation & Reporting
    Python validation scripts (validate-registers):c1, 2025-08-25, 7d
    Python dashboard generator                    :c2, after c1, 5d
    GitHub Actions governance-check workflow      :c3, 2025-09-01, 5d
    Monthly governance report — first issue       :c4, 2025-09-05, 3d
    30-day post-implementation review             :c5, 2025-09-25, 5d
    Executive briefing — autonomy model approved  :c6, 2025-09-30, 1d
```

---

## Phase 1 — Foundation (Days 1–30)
**July 1 – July 31, 2025**

### Goals
- Establish a complete, documented baseline of the Riverton Plant network
- Stand up the GitHub repository and governance framework structure
- Complete initial access rights review and identify remediation items
- Document all existing VLANs, switch ports, and wireless configurations

### Milestones

| # | Milestone | Owner | Target Date | Success Criteria |
|---|---|---|---|---|
| 1.1 | Network topology discovery complete | NAM Network Engineer | Jul 10 | Current-state diagram published in repo |
| 1.2 | VLAN matrix — all VLANs documented | NAM Network Engineer | Jul 17 | vlan-matrix.csv complete, 0 blank entries |
| 1.3 | Switch port inventory — 100% of managed switches | NAM Network Engineer | Jul 20 | switch-port-inventory.csv covers all 6 switches |
| 1.4 | Access rights review — baseline completed | NAM IT Manager | Jul 25 | access-rights-matrix.csv published, violations flagged |
| 1.5 | GitHub repo live with workflows published | NAM IT Manager | Jul 5 | README, workflows, and folder structure in place |
| 1.6 | All team members trained on change request workflow | NAM IT Manager | Jul 31 | 100% of team completes walkthrough |

### Key Tasks

**Week 1 (Jul 1–7)**
- [ ] Stand up `nam-infrastructure-autonomy-demo` GitHub repository
- [ ] Define folder structure and commit README and executive summary
- [ ] Begin physical walk-down of all three production zones and server room
- [ ] Capture all switch configurations via CLI export

**Week 2 (Jul 8–14)**
- [ ] Complete topology diagrams (current state)
- [ ] Begin VLAN audit — compare switch config to documented VLANs
- [ ] Export switch port table for all managed switches
- [ ] Pull active directory / identity report for access rights baseline

**Week 3 (Jul 15–21)**
- [ ] Finalize VLAN matrix CSV with all zones confirmed
- [ ] Complete switch port inventory — flag orphan ports and undocumented assignments
- [ ] Review wireless controller config — document all SSIDs, VLAN mappings
- [ ] Identify accounts with excessive privilege (flag for Phase 2 remediation)

**Week 4 (Jul 22–31)**
- [ ] Publish access rights matrix with remediation recommendations
- [ ] Finalize infrastructure request workflow document
- [ ] Finalize firewall rule change workflow document
- [ ] Conduct team walkthrough of GitHub-based change request process
- [ ] Phase 1 review meeting with Site Director

### Phase 1 Risks

| Risk | Likelihood | Mitigation |
|---|---|---|
| Switch configs not exported cleanly (older firmware) | Medium | Manual CLI session with engineer; allocate extra time |
| Access rights data requires AD admin access | Low | Coordinate with Global IT for read-only export |
| Team resistance to new documentation workflow | Low | Demonstrate value early with Phase 1 quick wins |

---

## Phase 2 — Governance (Days 31–60)
**August 1 – August 31, 2025**

### Goals
- Complete full firewall rule audit and retire stale rules
- Implement OT/IT segmentation in Zones A and B
- Execute quarterly DR/backup validation test
- Stand up formal change management process on GitHub

### Milestones

| # | Milestone | Owner | Target Date | Success Criteria |
|---|---|---|---|---|
| 2.1 | Firewall rule audit complete | NAM Security Lead | Aug 14 | firewall-rule-register.csv complete; all rules with justification |
| 2.2 | 15+ stale firewall rules retired | NAM Security Lead | Aug 20 | Retirement documented with change tracker entries |
| 2.3 | OT/IT segmentation — Zone A live | NAM Network Engineer + OT Liaison | Aug 15 | PLC/HMI traffic isolated; tested and verified |
| 2.4 | OT/IT segmentation — Zone B live | NAM Network Engineer + OT Liaison | Aug 25 | Same criteria as Zone A |
| 2.5 | DR/Backup validation test executed | NAM Systems Engineer | Aug 12 | dr-backup-checklist.csv completed; RTO documented |
| 2.6 | Risk register published | NAM Security Lead | Aug 5 | risk-register.csv with all identified risks scored |
| 2.7 | First GitHub-based change requests processed | NAM Team | Aug 31 | ≥ 5 changes processed via documented workflow |

### Key Tasks

**Week 5 (Aug 1–7)**
- [ ] Begin firewall rule export and analysis
- [ ] Cross-reference rules against VLAN matrix and topology
- [ ] Flag rules with no business justification or owner
- [ ] Publish initial risk register with top 10 findings

**Week 6 (Aug 8–14)**
- [ ] Complete firewall rule audit — categorize each rule (retain / modify / retire)
- [ ] Execute DR test — full restore of test VM from backup
- [ ] Submit rule retirement requests for stale rules (15+ target)
- [ ] Begin OT/IT segmentation design for Zone A with OT vendor

**Week 7 (Aug 15–21)**
- [ ] Deploy OT/IT segmentation in Zone A (scheduled maintenance window)
- [ ] Validate OT communication post-segmentation — PLC/HMI functionality confirmed
- [ ] Process stale firewall rule retirements
- [ ] Submit change management process to Site Director for sign-off

**Week 8 (Aug 22–31)**
- [ ] Deploy OT/IT segmentation in Zone B
- [ ] Finalize all Phase 2 registers and push to GitHub
- [ ] Update risk register to reflect mitigated items
- [ ] Phase 2 review meeting with Site Director

### Phase 2 Risks

| Risk | Likelihood | Mitigation |
|---|---|---|
| OT segmentation disrupts production line communication | Medium | Test in maintenance window; full rollback plan; OT vendor on-site |
| Firewall rule audit reveals undocumented dependencies | High | Allow extra time; schedule impacted system owners for review |
| DR test reveals backup corruption or incomplete sets | Medium | Begin test with lowest-risk system; escalate to Global IT if systemic |

---

## Phase 3 — Automation & Reporting (Days 61–90)
**September 1 – September 30, 2025**

### Goals
- Deploy Python validation scripts for all governance registers
- Automate governance health checks via GitHub Actions
- Publish first monthly governance report
- Conduct executive briefing and get formal approval of NAM autonomy model

### Milestones

| # | Milestone | Owner | Target Date | Success Criteria |
|---|---|---|---|---|
| 3.1 | validate-registers.py deployed and tested | NAM Engineer (Automation) | Sep 7 | Script passes on clean data; catches 5+ known error types |
| 3.2 | generate-dashboard.py produces governance report | NAM Engineer (Automation) | Sep 12 | Dashboard output matches monthly report content |
| 3.3 | GitHub Actions governance-check.yml live | NAM Engineer (Automation) | Sep 8 | CI/CD fires on CSV push; blocks invalid data merges |
| 3.4 | First monthly governance report published | NAM IT Manager | Sep 5 | Report covers all 8 governance domains |
| 3.5 | Executive briefing delivered | NAM IT Manager + Site Director | Sep 30 | Formal approval of NAM autonomy model received |
| 3.6 | 30-day post-implementation review complete | NAM Team | Sep 30 | All metrics tracked against baseline |

### Key Tasks

**Week 9 (Sep 1–7)**
- [ ] Develop and test `validate-registers.py`
- [ ] Develop and test `generate-dashboard.py`
- [ ] Finalize `governance-check.yml` GitHub Actions workflow
- [ ] Draft first monthly governance report

**Week 10 (Sep 8–14)**
- [ ] Deploy GitHub Actions workflow — test with intentional data errors
- [ ] Publish monthly governance report to `reports/` directory
- [ ] Conduct peer review of all governance documents
- [ ] Remediate any outstanding register gaps identified by automation

**Week 11–12 (Sep 15–30)**
- [ ] 30-day post-implementation review: compare metrics to Day 1 baseline
- [ ] Update roadmap with 180-day extension (Phase 4 planning)
- [ ] Deliver executive briefing — present metrics, risk reduction, and autonomy model
- [ ] Formal sign-off: NAM Infrastructure Autonomy Framework approved

---

## Success Metrics Summary

| Metric | Day 1 Baseline | Day 30 Target | Day 60 Target | Day 90 Target |
|---|---|---|---|---|
| Network topology documented | 0% | 100% | 100% | 100% |
| VLANs in register | 3 of 7 | 10 of 10 | 10 of 10 | 10 of 10 |
| Firewall rules with justification | ~40% | ~40% | 100% | 100% |
| Stale rules retired | 0 | 0 | 15+ | 20+ |
| OT/IT segmented zones | 0 of 3 | 0 of 3 | 2 of 3 | 3 of 3 |
| Access rights reviewed | 0% | 100% | 100% | 100% |
| DR test executed (this year) | 0 | 0 | 1 | 2 |
| Changes via GitHub workflow | 0 | 3+ | 15+ | 30+ |
| Average change lead time | 7–14 days | 3–5 days | 1–2 days | < 1 day |
| GitHub Actions checks passing | N/A | Deployed | 95%+ pass | 99%+ pass |

---

## Phase 4 — Horizon (Days 91–180)

Items identified for the next planning cycle:

- **Network Access Control (NAC):** 802.1X port-based authentication for corporate endpoints
- **OT Zone C segmentation:** Complete the three-zone segmentation program
- **SIEM integration:** Ship NAM site logs to enterprise SIEM for correlated alerting
- **Wireless upgrade:** Replace unmanaged APs with enterprise-managed access points
- **Patch management automation:** Automated patch compliance reporting for servers
- **Vendor SLA dashboard:** Live tracking of ISP and vendor SLA performance

---

*This roadmap is a portfolio demonstration document. All organizations, names, dates, and scenarios are entirely fictional.*
