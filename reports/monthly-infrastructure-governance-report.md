# Monthly Infrastructure Governance Report
## FictaCorp NAM — Riverton Plant

**Report Period:** June 2025  
**Prepared by:** NAM IT Manager  
**Distribution:** Site Director, Global IT (Advisory), NAM Infrastructure Team  
**Classification:** Internal — Portfolio Demonstration Document

---

## 1. Executive Summary

June 2025 marks the **launch month of the NAM Infrastructure Autonomy Framework** at the Riverton Plant. This is the first monthly governance report produced under the new framework and establishes baselines for all key metrics.

This month, the NAM team accomplished:

- Stood up the GitHub-based governance repository with all seven governance registers
- Documented the complete site network topology (current state and target state)
- Completed Phase 1 foundation work: VLAN matrix, switch port inventory, and initial access rights review
- Implemented OT/IT segmentation for Production Zone A — a critical security milestone
- Processed **13 infrastructure changes** through the new formal workflow (previously 0 changes were formally tracked)
- Executed a monthly DR/backup validation test — RTO achieved in **47 minutes** against a 4-hour target
- Identified and remediated **2 accounts** with excessive privilege during the access rights baseline review

**Overall governance health: 🟡 Developing** — all registers are live; active open risks require Phase 2 mitigation work.

---

## 2. Change Management Summary

### 2.1 Change Activity This Month

| Metric | Value |
|---|---|
| Total changes processed | 13 |
| Changes completed successfully | 13 (100%) |
| Changes rolled back | 0 |
| Changes requiring escalation to Global IT | 1 (OT segmentation — coordination) |
| Average implementation time (Low risk) | 1.8 hours |
| Average implementation time (all changes) | 2.8 hours |

### 2.2 Changes by Category

| Category | Count | Notes |
|---|---|---|
| Network Documentation | 2 | Topology and VLAN baseline |
| VLAN Management | 2 | VLAN 41 (Warehouse Wi-Fi) + VLAN 70/71 (OT) |
| LAN Port Management | 1 | Same-day port activation — was 7-10 days via Global IT |
| OT/IT Segmentation | 2 | Zone A firewall deployment (High-risk — managed successfully) |
| Access Rights Review | 1 | Quarterly baseline — 2 accounts remediated |
| Firewall — Type 1 | 2 | Internal rule additions and 1 stale rule retired |
| Server Support | 1 | June patching cycle |
| Backup Validation | 1 | Monthly DR test |
| Wireless Changes | 1 | Guest SSID session timeout update |

### 2.3 Before vs. After — Change Lead Times

| Change Type | Before (Global IT queue) | After (NAM Autonomous) | Time Saved |
|---|---|---|---|
| LAN port activation | 7–10 days | Same day (0.5h) | ~8 days |
| Printer deployment | 5–7 days | 1.5 hours | ~6 days |
| VLAN creation | 10–14 days | 3 hours | ~12 days |
| Firewall rule (internal) | 14–21 days | 2 hours + same-day approval | ~15 days |
| Wireless SSID change | 7–10 days | 0.5 hours | ~9 days |
| Security patching | 3–5 days (triage only) | Completed in maintenance window | ~3 days |

---

## 3. Network & VLAN Governance

### 3.1 VLAN Register Status

| Metric | Value |
|---|---|
| Total VLANs documented | 10 |
| VLANs active | 10 |
| VLANs with review date current (last 90 days) | 10 / 10 (100%) |
| Previously undocumented VLANs now captured | 7 (VLANs 10, 40, 41, 50, 70, 71, 80 were new or undocumented) |

All VLANs are now documented in `governance-data/vlan-matrix.csv` with confirmed zone, subnet, ownership, and security level. This represents a complete transition from the prior state where only 3 of 7 VLANs had any documentation.

### 3.2 OT/IT Segmentation Progress

| Zone | Segmentation Status | Notes |
|---|---|---|
| Production Zone A | ✅ Complete | OT firewall inline — PLC/HMI isolated from IT |
| Production Zone B | 🔄 In Progress | Scheduled for August maintenance window |
| Production Zone C | 📋 Planned | Phase 3 scope |

Zone A segmentation was implemented in a Saturday 10 PM–4 AM maintenance window with zero production impact and OT vendor on-site support. All PLC/HMI communications confirmed operational post-segmentation.

---

## 4. Firewall Rule Governance

### 4.1 Rule Register Status

| Metric | Value |
|---|---|
| Total rules in register | 18 |
| Active rules | 16 |
| Retired rules | 1 |
| Expired (pending action) | 1 (RVT-2025-016 — action in progress) |
| Rules with documented business justification | 17 / 18 (94%) |
| Rules reviewed in last 90 days | 18 / 18 (100%) |
| Active rules past expiry date | 0 (1 expired rule in process of formal retirement) |
| Permit rules with overly broad scope | 1 (flagged for Phase 2 review) |

### 4.2 Firewall Audit Progress

A full firewall rule audit is planned for July–August (Phase 2). Current status:

- **Rule RVT-2025-016** (expired vendor SSH) formally retired this month — CHG-2025-06-008
- **18 rules now documented** with justification, owner, and expiry/review date
- Estimated 15+ additional stale rules expected to be found during full audit (legacy system inherited)
- Quarterly rule review cycle now established

### 4.3 OT Firewall Rules

Two new OT-specific firewall rules added this month:

- **RVT-2025-005** — Historian data feed (OT → Server, Type 4, reviewed by Global IT Security)
- **RVT-2025-014** — Explicit OT-to-internet block (Critical — zero hits expected; alert if triggered)

---

## 5. Access Rights & RBAC

### 5.1 Access Review Results

| Metric | Value |
|---|---|
| Total roles in matrix | 12 |
| Active roles | 12 |
| Access rights reviews completed | 1 (quarterly baseline) |
| Excessive privilege findings | 2 (both remediated) |
| Accounts pending review | 0 |
| Next scheduled review | September 1, 2025 |

**Findings remediated this month:**
- User A: Held server admin rights following a role change in Q1 — removed
- User B: Held duplicate role assignments — consolidated to least-privilege equivalent

### 5.2 Vendor Access Controls

New vendor access policy implemented this month:
- All vendor access requires NAM team escort or active session monitoring
- Jump server is the only permitted remote access point — no direct VPN to production
- Vendor session duration now recorded in change tracker (all historical vendor access was unlogged)

---

## 6. DR / Backup Validation

### 6.1 Monthly Test Results

| Test | System | Date | RTO Target | RTO Actual | Result |
|---|---|---|---|---|---|
| Full restore — test VM | File Server | Jun 18 | 4.0 hours | **47 minutes** | ✅ Pass |
| Backup integrity check | ERP Server | Jun 18 | N/A | N/A | ✅ Pass (with finding) |
| Catalog verification | All servers | Jun 18 | N/A | N/A | ✅ Pass |

### 6.2 Finding — Backup Schedule Conflict

**Finding:** Two incremental backup jobs (June 14 and 16) completed with checksum mismatches.

**Root Cause:** Backup window (11 PM–1 AM) overlapped with switch maintenance window, causing network interruption during backup job transmission.

**Resolution:** Backup schedule moved to 1 AM – 3 AM. Jobs re-ran successfully. Documented in CHG-2025-06-013.

**DR test frequency:** Monthly (starting this month). Prior cadence: annually.

---

## 7. Risk Register Summary

### 7.1 Risk Profile This Month

| Rating | Open Risks | Change from Last Month |
|---|---|---|
| 🔴 Critical | 1 | Baseline (RSK-009 — EOL HMI OS; Zone A resolved) |
| 🟠 High | 3 | Baseline (RSK-002, RSK-003, RSK-010) |
| 🟡 Medium | 3 | Baseline |
| 🟢 Low | 0 | — |
| ✅ Mitigated / Closed | 3 | RSK-008, RSK-010, RSK-006 partially |

### 7.2 Key Risk Updates

| Risk ID | Title | Status Update |
|---|---|---|
| RSK-001 | OT lateral movement | 🔄 Zone A complete — Zone B in progress |
| RSK-009 | EOL HMI OS (Win 7) | 🔄 Zone A HMIs upgraded — Zone B scheduled |
| RSK-010 | Undocumented change process | ✅ **Mitigated** — GitHub workflow live, 13 changes tracked |
| RSK-008 | Guest Wi-Fi bridging risk | ✅ **Mitigated** — captive portal + deny rule monitoring active |
| RSK-002 | Undocumented FW rules | 🔄 Register 94% complete — full audit in Phase 2 |
| RSK-004 | Backup integrity | 🔄 Finding resolved — monthly testing now established |

---

## 8. Vendor & ISP Coordination

### 8.1 Open Vendor Items

| Vendor | Type | Issue | Status | Owner |
|---|---|---|---|---|
| OT Systems Vendor | OT maintenance | Zone B HMI upgrade — quoting | In Progress | NAM OT-IT Liaison |
| Telecom Provider A | ISP circuit | LTE failover circuit RFQ | In Progress | NAM IT Manager |
| Telecom Provider B | ISP circuit | LTE failover circuit RFQ | In Progress | NAM IT Manager |
| Hardware Vendor | Switch procurement | Core switch redundancy — FY26 budget | Pending budget approval | NAM IT Manager |

### 8.2 ISP Performance

| Metric | Value |
|---|---|
| Circuit availability (June) | 100% |
| Planned maintenance windows | 0 |
| Unplanned outages | 0 |
| Open ISP tickets | 1 (LTE failover RFQ) |

---

## 9. Next Month (July 2025) — Key Deliverables

| # | Deliverable | Owner | Target Date |
|---|---|---|---|
| 1 | Begin firewall rule audit — full ruleset | NAM Security Lead | Jul 14 |
| 2 | Execute monthly DR test — ERP server focus | NAM Systems Engineer | Jul 18 |
| 3 | OT Zone B segmentation — design complete | NAM OT-IT Liaison | Jul 25 |
| 4 | VLAN audit — confirm all 10 VLANs are active and in use | NAM Network Engineer | Jul 20 |
| 5 | Process minimum 10 change requests via GitHub workflow | NAM Team | Jul 31 |
| 6 | Publish governance dashboard (auto-generated) | Automation | Jul 31 |

---

## 10. Metrics Trend (Month 1 — Baseline)

| Metric | Jun Baseline | Jul Target | Sep 90-Day Target |
|---|---|---|---|
| VLANs documented | 10 / 10 (100%) | Maintain | Maintain |
| FW rules with justification | 17 / 18 (94%) | 18 / 18 (100%) | 100% + audit complete |
| OT zones segmented | 1 / 3 (33%) | 1 / 3 | 3 / 3 (100%) |
| Avg. change lead time | 2.8h | < 2h | < 1h |
| Monthly DR tests executed | 1 | 1 | 1 (ongoing) |
| Open Critical risks | 1 | 1 | 0 |
| GitHub changes tracked | 13 | 20+ | 30+ |

---

*This report was prepared as part of the NAM Infrastructure Autonomy Framework. All data, organizations, names, and scenarios are entirely fictional and created for portfolio demonstration purposes only.*
