# Target State Network Topology
## FictaCorp NAM — Riverton Plant (To-Be)

> **Note:** All IP ranges, device names, VLAN IDs, and topology details are entirely fictional and used for portfolio demonstration only.

---

## Architecture Principles

The target state architecture is guided by four design principles:

1. **Zone-based segmentation** — Every device class has a defined network zone with controlled inter-zone communication
2. **OT/IT hard separation** — Industrial control systems are isolated from corporate IT at the switch layer, enforced by a dedicated OT/IT firewall
3. **Documented and governed** — Every VLAN, firewall rule, switch port, and wireless SSID is recorded in a version-controlled register
4. **Locally managed with global visibility** — NAM team operates autonomously within defined boundaries; global IT retains read access and escalation authority

---

## Target State Topology Diagram

```mermaid
graph TD
    subgraph INTERNET["☁️ Internet / WAN"]
        ISP["ISP — Tier 1 Circuit\n1Gbps Fiber"]
    end

    subgraph GLOBAL_IT["🌐 Global IT (Remote — Advisory & Escalation)"]
        GWFW["Global Edge Firewall\n(Policy templates provided to NAM)"]
        GCORE["Global MPLS Core\n(Enterprise WAN)"]
        SIEM["Enterprise SIEM\n(Receives NAM syslog)"]
    end

    subgraph RIVERTON["🏭 Riverton Plant — NAM Site (Governed Autonomy)"]

        subgraph EDGE["Edge / Perimeter"]
            SITEFW["Site Edge Firewall\n[NAM-managed with approved ruleset]\nZones: UNTRUST / DMZ / TRUST"]
        end

        subgraph CORE_DIST["Core / Distribution Layer"]
            CORE_SW["Core Switch — Layer 3\nVLAN Routing: 10,20,30,40,50,60,70,80"]
        end

        subgraph MGMT["🔵 VLAN 10 — Management Zone"]
            MGMT_JUMP["Jump Server / Bastion Host\n[NAM admin access only]"]
            MGMT_NMS["Network Monitoring\n[NMS — Syslog + SNMP]"]
        end

        subgraph SERVER_ZONE["🔵 VLAN 20 — Server Zone"]
            SRV1["File Server\n[Win Server 2022]"]
            SRV2["ERP Application Server\n[Patched — quarterly cycle]"]
            SRV3["Backup Appliance\n[Monthly tested — documented]"]
        end

        subgraph OFFICE_ZONE["🟢 VLAN 30 — Corporate / User Zone"]
            SW_OFF1["Access Switch — Floor 1\n[Managed — 802.1X ready]"]
            SW_OFF2["Access Switch — Floor 2\n[Managed — 802.1X ready]"]
            PC1["User Workstations\n~40 endpoints"]
            PRNT["Printers\nVLAN 50 — Print Zone"]
        end

        subgraph WIFI_ZONE["🟢 VLAN 40 / 41 — Wireless Zone"]
            WLC["Wireless LAN Controller\n[NAM-managed]"]
            SSID_CORP["SSID: NAM-Corporate → VLAN 30"]
            SSID_WH["SSID: NAM-Warehouse → VLAN 60"]
            SSID_GUEST["SSID: NAM-Guest → VLAN 80 (Internet only)"]
        end

        subgraph WAREHOUSE_ZONE["🟡 VLAN 60 — Warehouse / Logistics Zone"]
            SW_WH["Access Switch — Warehouse\n[Managed 48-port]"]
            SCAN["Barcode Scanners\n[Dedicated VLAN]"]
            FORK["Forklift Terminals\n[Isolated from office VLAN]"]
        end

        subgraph OT_FW["🔴 OT/IT Segmentation Firewall\n[Inline — Production Zones A & B]"]
            OTFW["Dedicated OT Firewall\n[Permit-list only — default deny]\nCompliant: NIST SP 800-82 / IEC 62443"]
        end

        subgraph PROD_A["🔴 VLAN 70 — OT Zone A (Hard-Segmented)"]
            SW_PA["OT Switch — Zone A\n[Managed — OT VLAN only]"]
            PLC_A["PLC Controllers × 3\n[Isolated from IT]"]
            HMI_A["HMI Stations × 2\n[Upgraded — patched]"]
            CAM_A["IP Cameras × 4\n[Separate camera VLAN 71]"]
        end

        subgraph PROD_B["🔴 VLAN 70 — OT Zone B (Hard-Segmented)"]
            SW_PB["OT Switch — Zone B\n[Managed — OT VLAN only]"]
            PLC_B["PLC Controllers × 2"]
            HMI_B["HMI Stations × 1"]
        end

        subgraph GUEST_DMZ["🟣 VLAN 80 — Guest / Untrusted"]
            GUEST["Guest Wi-Fi\n[Internet access only — no LAN routing]"]
        end
    end

    ISP --> GWFW
    GWFW --> GCORE
    GCORE --> SITEFW
    SITEFW --> CORE_SW

    CORE_SW --> MGMT_JUMP
    CORE_SW --> MGMT_NMS
    CORE_SW --> SRV1
    CORE_SW --> SRV2
    CORE_SW --> SRV3
    CORE_SW --> SW_OFF1
    CORE_SW --> SW_OFF2
    CORE_SW --> WLC
    CORE_SW --> SW_WH
    CORE_SW --> OTFW
    CORE_SW --> GUEST

    SW_OFF1 --> PC1
    SW_OFF2 --> PC1
    SW_OFF1 --> PRNT
    WLC --> SSID_CORP
    WLC --> SSID_WH
    WLC --> SSID_GUEST
    SW_WH --> SCAN
    SW_WH --> FORK

    OTFW --> SW_PA
    OTFW --> SW_PB
    SW_PA --> PLC_A
    SW_PA --> HMI_A
    SW_PA --> CAM_A
    SW_PB --> PLC_B
    SW_PB --> HMI_B

    MGMT_NMS --> SIEM

    style PROD_A fill:#ffe0e0,stroke:#cc0000
    style PROD_B fill:#ffe0e0,stroke:#cc0000
    style OT_FW fill:#ffcccc,stroke:#990000
    style MGMT fill:#cce0ff,stroke:#0066cc
    style GLOBAL_IT fill:#e8eaf6,stroke:#3949ab
    style INTERNET fill:#e8f5e9,stroke:#388e3c
    style GUEST_DMZ fill:#f3e5f5,stroke:#7b1fa2
```

---

## VLAN Design — Target State

| VLAN ID | Zone Name | Segment | Inter-VLAN Routing | Purpose |
|---|---|---|---|---|
| 10 | Management | MGMT | Restricted (jump only) | Infrastructure management access |
| 20 | Server | SERVER | Controlled | File, app, and backup servers |
| 30 | Corporate | CORP | Standard | User workstations, corporate endpoints |
| 40 | Wireless-Corp | WIFI | Bridges to VLAN 30 | Corporate wireless clients |
| 41 | Wireless-WH | WIFI-WH | Bridges to VLAN 60 | Warehouse wireless devices |
| 50 | Print | PRINT | Print traffic only | Printers — isolated print zone |
| 60 | Warehouse | WH | Controlled | Scanners, forklift terminals |
| 70 | OT Production | OT | ❌ No IT routing (firewall only) | PLCs, HMIs — hard-segmented |
| 71 | Camera | CAM | Camera mgmt only | IP cameras — isolated from OT |
| 80 | Guest | GUEST | Internet only | Contractor / visitor Wi-Fi |

---

## OT/IT Segmentation Policy

```mermaid
flowchart LR
    subgraph IT["Corporate IT Network (VLANs 10-60)"]
        CORP["User Endpoints\nVLAN 30"]
        SERVERS["Servers\nVLAN 20"]
        MGMT["Management\nVLAN 10"]
    end

    subgraph FW["OT/IT Firewall\n[Inline — Default Deny]"]
        RULES["Permit Rules:\n✅ HMI → Historian (TCP 102)\n✅ Historian → Server (TCP 443)\n✅ MGMT → HMI (SSH — jump only)\n❌ All other traffic DENIED"]
    end

    subgraph OT["OT Network (VLAN 70)"]
        PLC["PLC Controllers"]
        HMI["HMI Stations"]
        HIST["Historian Server\n[DMZ placement]"]
    end

    MGMT -->|"Jump server\nSSH only"| FW
    FW --> HMI
    HMI --> PLC
    HMI --> HIST
    HIST -->|"Read-only\ndata feed"| SERVERS

    style IT fill:#e3f2fd,stroke:#1565c0
    style FW fill:#fff3e0,stroke:#e65100
    style OT fill:#fce4ec,stroke:#c62828
```

---

## Change Management — Target State (NAM Autonomous)

```mermaid
sequenceDiagram
    actor ENG as NAM Engineer
    actor MGR as NAM IT Manager
    actor GITHUB as GitHub (Automated)
    actor GLOBAL as Global IT (Notify Only)

    ENG->>GITHUB: Open GitHub Issue (Change Request)
    GITHUB->>GITHUB: Auto-validate: required fields present?
    ENG->>MGR: Request approval (same-day review)
    MGR->>GITHUB: Approve via PR comment
    ENG->>ENG: Implement change (same day / next window)
    ENG->>GITHUB: Update governance register CSV via PR
    GITHUB->>GITHUB: Governance check runs (CI/CD)
    GITHUB->>GLOBAL: Automated weekly digest (visibility only)
    Note over ENG,GITHUB: Total elapsed: hours to 1–2 days
```

---

## Target State Improvement Summary

| Metric | Current State | Target State |
|---|---|---|
| VLANs documented | 3 of 7 (partial) | 10 of 10 (complete) |
| OT/IT segmented zones | 0 of 3 | 3 of 3 |
| Network changes requiring Global IT | ~95% | < 20% |
| Average change lead time | 7–14 days | < 2 days |
| Network monitoring coverage | 0% | 100% (all VLANs) |
| Firewall rules documented | ~40% | 100% |
| Access rights reviewed (last 90 days) | 0% | 100% |

---

*Target state design created as part of the NAM Infrastructure Autonomy initiative. All data is fictional.*
