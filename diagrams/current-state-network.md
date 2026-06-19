# Current State Network Topology
## FictaCorp NAM — Riverton Plant (As-Is)

> **Note:** All IP ranges, device names, VLAN IDs, and topology details are entirely fictional and used for portfolio demonstration only.

---

## Architecture Overview

The current network at the Riverton Plant operates with a flat, under-segmented architecture that reflects organic growth over eight years without a formal network governance process. Key characteristics of the current state:

- **Single-tier core/distribution** — no dedicated distribution layer
- **OT and IT traffic co-mingled** on shared switch infrastructure in three production zones
- **No formal VLAN governance** — VLAN assignments managed ad hoc
- **Internet edge managed exclusively by Global IT** — NAM team has read-only access
- **Wireless infrastructure undocumented** — SSIDs and VLAN mappings exist only in vendor portal
- **No network monitoring** — alerts routed to Global IT NOC with 4-hour response SLA

---

## Current State Topology Diagram

```mermaid
graph TD
    subgraph INTERNET["☁️ Internet / WAN"]
        ISP["ISP — Tier 1 Circuit\n1Gbps Fiber"]
    end

    subgraph GLOBAL_IT["🌐 Global IT (Remote — Different Time Zone)"]
        GWFW["Global Edge Firewall\n(Managed by Global IT)"]
        GCORE["Global MPLS Core\n(Enterprise WAN)"]
    end

    subgraph RIVERTON["🏭 Riverton Plant — NAM Site"]
        
        subgraph EDGE["Edge Layer"]
            SITEFW["Site Perimeter Router\n[Read-Only for NAM Team]"]
        end

        subgraph CORE["Core / Collapsed Distribution"]
            SW_CORE["Core Switch Stack\nVLANs: 10,20,30,40,50,60\n[Undocumented]"]
        end

        subgraph SERVER["Server Room"]
            SRV1["File Server\n[Win Server 2019]"]
            SRV2["Application Server\n[ERP — Legacy]"]
            SRV3["Backup Appliance\n[Last tested: 11mo ago]"]
        end

        subgraph OFFICE["Office Wing — Floor 1 & 2"]
            SW_OFF1["Access Switch — Floor 1\n24-port unmanaged"]
            SW_OFF2["Access Switch — Floor 2\n24-port unmanaged"]
            PC1["User Workstations\n~40 endpoints"]
            PRNT["Printers\n[On IT VLAN — undocumented]"]
        end

        subgraph WAREHOUSE["Warehouse / Shipping"]
            SW_WH["Access Switch — Warehouse\n48-port managed"]
            SCAN["Barcode Scanners\n[Wi-Fi — VLAN unknown]"]
            FORK["Forklift Terminals\n[Wired — same VLAN as office]"]
        end

        subgraph PROD_A["🔴 Production Zone A — OT/IT Mixed"]
            SW_PA["Access Switch — Zone A\n[OT + IT on VLAN 30]"]
            PLC_A["PLC Controllers × 3\n[No segmentation from IT]"]
            HMI_A["HMI Stations × 2\n[Windows 7 — unpatched]"]
            CAM_A["IP Cameras × 4\n[On same VLAN as PLC]"]
        end

        subgraph PROD_B["🔴 Production Zone B — OT/IT Mixed"]
            SW_PB["Access Switch — Zone B\n[OT + IT on VLAN 30]"]
            PLC_B["PLC Controllers × 2"]
            HMI_B["HMI Stations × 1"]
        end

        subgraph WIFI["Wireless Infrastructure"]
            WLC["Wireless LAN Controller\n[Cloud-managed — Global IT access only]"]
            AP1["APs × 6 (Office)"]
            AP2["APs × 4 (Warehouse)"]
        end
    end

    ISP --> GWFW
    GWFW --> GCORE
    GCORE --> SITEFW
    SITEFW --> SW_CORE

    SW_CORE --> SW_OFF1
    SW_CORE --> SW_OFF2
    SW_CORE --> SW_WH
    SW_CORE --> SW_PA
    SW_CORE --> SW_PB
    SW_CORE --> SRV1
    SW_CORE --> SRV2
    SW_CORE --> SRV3
    SW_CORE --> WLC

    SW_OFF1 --> PC1
    SW_OFF1 --> PRNT
    SW_OFF2 --> PC1
    SW_WH --> SCAN
    SW_WH --> FORK
    SW_PA --> PLC_A
    SW_PA --> HMI_A
    SW_PA --> CAM_A
    SW_PB --> PLC_B
    SW_PB --> HMI_B
    WLC --> AP1
    WLC --> AP2

    style PROD_A fill:#ffcccc,stroke:#cc0000
    style PROD_B fill:#ffcccc,stroke:#cc0000
    style GLOBAL_IT fill:#cce0ff,stroke:#0066cc
    style INTERNET fill:#e8f5e9,stroke:#388e3c
```

---

## Current State Findings Summary

### Critical Issues

| ID | Finding | Severity | Zone |
|---|---|---|---|
| CS-001 | OT and IT endpoints share VLAN 30 across Zones A and B | 🔴 Critical | Production |
| CS-002 | HMI stations running Windows 7 with no patch management | 🔴 Critical | Production |
| CS-003 | No network segmentation between PLC, HMI, and IP cameras | 🔴 Critical | Production |
| CS-004 | Wireless VLAN assignments undocumented | 🟠 High | Warehouse/Office |
| CS-005 | Core switch VLAN table undocumented — relies on tribal knowledge | 🟠 High | Core |
| CS-006 | Backup appliance untested for 11 months | 🟠 High | Server Room |
| CS-007 | Forklift terminals on same VLAN as office workstations | 🟡 Medium | Warehouse |
| CS-008 | No network monitoring or alerting at site level | 🟡 Medium | All |
| CS-009 | Floor 1 & 2 switches are unmanaged — no VLAN enforcement capability | 🟡 Medium | Office |

### VLAN Inventory (Current — Partially Documented)

| VLAN ID | Reported Name | Confirmed Devices | Status |
|---|---|---|---|
| 1 | Default/Native | Unknown — likely everything | ⚠️ Undocumented |
| 10 | Management | Core switches (partial) | ⚠️ Partial |
| 20 | Servers | File, App servers | ✅ Confirmed |
| 30 | Mixed-Use | OT + IT + Warehouse | 🔴 Compliance Gap |
| 40 | Wireless | Office Wi-Fi (unconfirmed) | ⚠️ Unconfirmed |
| 50 | Unknown | Unknown | ❌ No records |
| 60 | Unknown | Unknown | ❌ No records |

---

## Change Management Dependency Map (Current)

```mermaid
sequenceDiagram
    actor NAM as NAM Team
    actor GLOBAL as Global IT (Remote)
    
    NAM->>GLOBAL: Submit change request via ticketing system
    Note over GLOBAL: 7–14 day queue
    GLOBAL->>GLOBAL: Review, schedule, assign
    GLOBAL->>NAM: Request additional documentation
    NAM->>GLOBAL: Provide documentation (adds 2–3 days)
    GLOBAL->>GLOBAL: Implement change during maintenance window
    GLOBAL->>NAM: Notify completion
    Note over NAM: Total elapsed: 10–18 days
```

---

*Current state documentation captured as part of the NAM Infrastructure Autonomy initiative. All data is fictional.*
