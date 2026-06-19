#!/usr/bin/env python3
"""
generate-dashboard.py
NAM Infrastructure Autonomy Demo — Governance Health Dashboard Generator

Reads all governance CSV registers and generates a markdown governance
health dashboard report with key metrics, trend indicators, and
actionable findings.

Usage:
    python generate-dashboard.py [--output PATH] [--format md|html]

Output:
    reports/governance-dashboard-YYYY-MM.md  (default)

Author: NAM Infrastructure Team (Portfolio Demo — All data fictional)
"""

import csv
import sys
import os
import argparse
from pathlib import Path
from datetime import datetime, date
from collections import Counter, defaultdict

# ─── Configuration ─────────────────────────────────────────────────────────────

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "governance-data"
REPORTS_DIR = BASE_DIR / "reports"

TODAY = date.today()
REPORT_MONTH = TODAY.strftime("%B %Y")
REPORT_FILENAME = f"governance-dashboard-{TODAY.strftime('%Y-%m')}.md"


# ─── Data Loaders ──────────────────────────────────────────────────────────────

def load_csv(filename):
    filepath = DATA_DIR / filename
    if not filepath.exists():
        print(f"  [WARNING] File not found: {filepath}", file=sys.stderr)
        return []
    rows = []
    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows


# ─── Metric Calculators ────────────────────────────────────────────────────────

def get_vlan_metrics(vlans):
    total = len(vlans)
    active = sum(1 for v in vlans if v.get("status", "").strip() == "Active")
    reviewed_90d = 0
    for v in vlans:
        try:
            d = datetime.strptime(v.get("last_reviewed", ""), "%Y-%m-%d").date()
            if (TODAY - d).days <= 90:
                reviewed_90d += 1
        except ValueError:
            pass
    security_levels = Counter(v.get("security_level", "Unknown").strip() for v in vlans)
    return {
        "total": total,
        "active": active,
        "reviewed_90d": reviewed_90d,
        "review_pct": round(reviewed_90d / total * 100) if total else 0,
        "security_levels": dict(security_levels),
    }


def get_firewall_metrics(rules):
    total = len(rules)
    active = [r for r in rules if r.get("status", "").strip() == "Active"]
    retired = [r for r in rules if r.get("status", "").strip() == "Retired"]
    expired = [r for r in rules if r.get("status", "").strip() == "Expired"]
    with_justification = [r for r in active if r.get("business_justification", "").strip()]

    # Check for past-expiry active rules
    overdue = []
    for r in active:
        expiry = r.get("expiry_date", "").strip()
        if "Permanent" in expiry or not expiry:
            continue
        try:
            exp_date = datetime.strptime(expiry, "%Y-%m-%d").date()
            if exp_date < TODAY:
                overdue.append(r.get("rule_id", "?"))
        except ValueError:
            pass

    risk_counts = Counter(r.get("risk_rating", "Unknown").strip() for r in active)
    permit_any = [
        r.get("rule_id") for r in active
        if r.get("action", "").strip() == "Permit"
        and (r.get("src_ip_range", "").strip().lower() == "any"
             or r.get("dst_ip_range", "").strip().lower() == "any")
    ]

    return {
        "total": total,
        "active": len(active),
        "retired": len(retired),
        "expired": len(expired),
        "with_justification": len(with_justification),
        "justification_pct": round(len(with_justification) / len(active) * 100) if active else 0,
        "overdue_review": overdue,
        "risk_counts": dict(risk_counts),
        "permit_any_rules": permit_any,
    }


def get_change_metrics(changes):
    total = len(changes)
    completed = [c for c in changes if c.get("status", "").strip() == "Completed"]
    rolled_back = [c for c in changes if c.get("outcome", "").strip().lower().startswith("roll")]
    risk_levels = Counter(c.get("risk_level", "Unknown").strip() for c in changes)
    change_types = Counter(c.get("change_type", "Unknown").strip() for c in changes)

    # Average time to implement
    times = []
    for c in completed:
        try:
            t = float(c.get("time_to_implement_hrs", ""))
            times.append(t)
        except (ValueError, TypeError):
            pass
    avg_time = round(sum(times) / len(times), 1) if times else None

    # Changes this month
    this_month = []
    for c in changes:
        try:
            d = datetime.strptime(c.get("change_date", ""), "%Y-%m-%d").date()
            if d.year == TODAY.year and d.month == TODAY.month:
                this_month.append(c)
        except ValueError:
            pass

    return {
        "total": total,
        "completed": len(completed),
        "rolled_back": len(rolled_back),
        "success_rate": round(len(completed) / total * 100) if total else 0,
        "rollback_rate": round(len(rolled_back) / total * 100) if total else 0,
        "risk_levels": dict(risk_levels),
        "change_types": dict(change_types),
        "avg_time_hrs": avg_time,
        "this_month": len(this_month),
    }


def get_access_metrics(roles):
    total = len(roles)
    active = [r for r in roles if r.get("status", "").strip() == "Active"]
    overdue_review = []
    for r in active:
        try:
            d = datetime.strptime(r.get("next_review", ""), "%Y-%m-%d").date()
            if d < TODAY:
                overdue_review.append(r.get("role_id", "?"))
        except ValueError:
            pass
    return {
        "total": total,
        "active": len(active),
        "overdue_review": overdue_review,
        "compliant_pct": round((len(active) - len(overdue_review)) / len(active) * 100) if active else 0,
    }


def get_dr_metrics(tests):
    total = len(tests)
    passed = [t for t in tests if str(t.get("restore_success", "")).strip() == "Yes"]

    # Most recent test
    recent_date = None
    for t in tests:
        try:
            d = datetime.strptime(t.get("test_date", ""), "%Y-%m-%d").date()
            if recent_date is None or d > recent_date:
                recent_date = d
        except ValueError:
            pass

    days_since_test = (TODAY - recent_date).days if recent_date else None

    # RTO results
    rto_results = []
    for t in tests:
        target = t.get("rto_target_hrs", "").strip()
        actual = t.get("rto_actual_hrs", "").strip()
        if target and actual and actual not in ("N/A", "Not tested — integrity only", "Not measured — tabletop", "Not measured"):
            try:
                rto_results.append({
                    "system": t.get("system_tested", "?"),
                    "target": float(target),
                    "actual": float(actual),
                    "met": float(actual) <= float(target)
                })
            except ValueError:
                pass

    rto_met = sum(1 for r in rto_results if r["met"])
    return {
        "total_tests": total,
        "passed": len(passed),
        "pass_rate": round(len(passed) / total * 100) if total else 0,
        "days_since_test": days_since_test,
        "last_test_date": str(recent_date) if recent_date else "Never",
        "rto_tests": rto_results,
        "rto_met": rto_met,
        "rto_total": len(rto_results),
        "rto_pct": round(rto_met / len(rto_results) * 100) if rto_results else None,
    }


def get_risk_metrics(risks):
    open_risks = [r for r in risks if r.get("mitigation_status", "").strip() not in
                  ("Completed", "Accepted", "Transferred")]
    by_rating = Counter(r.get("risk_rating", "?").strip() for r in open_risks)
    overdue_mitigation = []
    for r in open_risks:
        try:
            d = datetime.strptime(r.get("target_date", ""), "%Y-%m-%d").date()
            if d < TODAY:
                overdue_mitigation.append(r.get("risk_id", "?"))
        except ValueError:
            pass

    return {
        "total": len(risks),
        "open": len(open_risks),
        "by_rating": dict(by_rating),
        "overdue_mitigation": overdue_mitigation,
        "critical_open": by_rating.get("Critical", 0),
        "high_open": by_rating.get("High", 0),
    }


# ─── Report Generator ──────────────────────────────────────────────────────────

def indicator(value, good_threshold, warn_threshold, higher_is_better=True):
    """Return a colored status indicator based on thresholds."""
    if higher_is_better:
        if value >= good_threshold:
            return "🟢"
        elif value >= warn_threshold:
            return "🟡"
        else:
            return "🔴"
    else:
        if value <= good_threshold:
            return "🟢"
        elif value <= warn_threshold:
            return "🟡"
        else:
            return "🔴"


def generate_markdown_report(vlans, rules, changes, roles, dr_tests, risks):
    vm = get_vlan_metrics(vlans)
    fm = get_firewall_metrics(rules)
    cm = get_change_metrics(changes)
    am = get_access_metrics(roles)
    dm = get_dr_metrics(dr_tests)
    rm = get_risk_metrics(risks)

    lines = []
    a = lines.append  # shorthand

    # Header
    a(f"# NAM Infrastructure Governance Dashboard")
    a(f"## {REPORT_MONTH}")
    a(f"")
    a(f"> **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ")
    a(f"> **Site:** FictaCorp Manufacturing — Riverton Plant (Fictional)  ")
    a(f"> **Report type:** Monthly Governance Health Dashboard")
    a(f"")
    a(f"---")
    a(f"")

    # ── Executive Summary Scorecard
    a(f"## 📊 Executive Scorecard")
    a(f"")
    a(f"| Domain | Metric | Value | Status |")
    a(f"|---|---|---|---|")

    vlan_ind = indicator(vm["review_pct"], 90, 70)
    a(f"| Network / VLAN | VLANs reviewed (last 90 days) | {vm['reviewed_90d']} / {vm['total']} ({vm['review_pct']}%) | {vlan_ind} |")

    fw_ind = indicator(fm["justification_pct"], 95, 80)
    a(f"| Firewall Governance | Rules with documented justification | {fm['with_justification']} / {fm['active']} active ({fm['justification_pct']}%) | {fw_ind} |")

    fw_expired_ind = "🟢" if not fm["overdue_review"] else "🔴"
    a(f"| Firewall Governance | Active rules past expiry date | {len(fm['overdue_review'])} rules | {fw_expired_ind} |")

    chg_ind = indicator(cm["success_rate"], 95, 85)
    a(f"| Change Management | Change success rate | {cm['success_rate']}% ({cm['completed']} / {cm['total']}) | {chg_ind} |")

    avg_time_display = f"{cm['avg_time_hrs']}h" if cm['avg_time_hrs'] else "N/A"
    avg_time_ind = indicator(cm['avg_time_hrs'] if cm['avg_time_hrs'] else 99, 2, 8, higher_is_better=False) if cm['avg_time_hrs'] else "⚪"
    a(f"| Change Management | Avg. time to implement | {avg_time_display} | {avg_time_ind} |")

    access_ind = indicator(am["compliant_pct"], 100, 85)
    a(f"| Access Rights | Roles with current review | {am['active'] - len(am['overdue_review'])} / {am['active']} ({am['compliant_pct']}%) | {access_ind} |")

    dr_days_ind = indicator(dm["days_since_test"] if dm["days_since_test"] else 999, 30, 35, higher_is_better=False) if dm["days_since_test"] else "🔴"
    a(f"| DR / Backup | Days since last test | {dm['days_since_test']} days ({dm['last_test_date']}) | {dr_days_ind} |")

    rto_display = f"{dm['rto_met']} / {dm['rto_total']} ({dm['rto_pct']}%)" if dm['rto_pct'] is not None else "N/A"
    rto_ind = indicator(dm['rto_pct'] if dm['rto_pct'] else 0, 100, 80) if dm['rto_pct'] is not None else "⚪"
    a(f"| DR / Backup | RTO targets met | {rto_display} | {rto_ind} |")

    risk_ind = "🟢" if rm["critical_open"] == 0 else ("🟡" if rm["critical_open"] == 1 else "🔴")
    a(f"| Risk | Open CRITICAL risks | {rm['critical_open']} | {risk_ind} |")

    high_ind = "🟢" if rm["high_open"] <= 1 else ("🟡" if rm["high_open"] <= 3 else "🔴")
    a(f"| Risk | Open HIGH risks | {rm['high_open']} | {high_ind} |")
    a(f"")
    a(f"---")
    a(f"")

    # ── VLAN Section
    a(f"## 🌐 VLAN Governance")
    a(f"")
    a(f"- **Total VLANs documented:** {vm['total']}")
    a(f"- **Active VLANs:** {vm['active']}")
    a(f"- **Reviewed in last 90 days:** {vm['reviewed_90d']} / {vm['total']}")
    a(f"")
    a(f"**Security Level Distribution:**")
    a(f"")
    a(f"| Security Level | Count |")
    a(f"|---|---|")
    for level, count in sorted(vm["security_levels"].items()):
        a(f"| {level} | {count} |")
    a(f"")

    # ── Firewall Section
    a(f"## 🔥 Firewall Rule Governance")
    a(f"")
    a(f"- **Total rules in register:** {fm['total']}")
    a(f"- **Active rules:** {fm['active']}")
    a(f"- **Retired rules:** {fm['retired']}")
    a(f"- **Rules with business justification:** {fm['with_justification']} / {fm['active']} ({fm['justification_pct']}%)")
    a(f"- **Active rules past expiry:** {len(fm['overdue_review'])}")
    a(f"- **Permit rules with broad scope ('Any'):** {len(fm['permit_any_rules'])}")
    a(f"")
    a(f"**Active Rules by Risk Rating:**")
    a(f"")
    a(f"| Risk Rating | Count |")
    a(f"|---|---|")
    for rating in ["Critical", "High", "Medium", "Low"]:
        count = fm["risk_counts"].get(rating, 0)
        a(f"| {rating} | {count} |")
    a(f"")
    if fm["overdue_review"]:
        a(f"> ⚠️ **Action Required:** The following active rules are past their expiry date and require review: `{', '.join(fm['overdue_review'])}`")
        a(f"")

    # ── Change Management Section
    a(f"## 🔄 Change Management")
    a(f"")
    a(f"- **Total changes this period:** {cm['total']}")
    a(f"- **Changes this month:** {cm['this_month']}")
    a(f"- **Completed successfully:** {cm['completed']} ({cm['success_rate']}%)")
    a(f"- **Rolled back:** {cm['rolled_back']} ({cm['rollback_rate']}%)")
    a(f"- **Average implementation time:** {cm['avg_time_hrs']}h (target: < 2h for Low-risk)")
    a(f"")
    a(f"**Changes by Risk Level:**")
    a(f"")
    a(f"| Risk Level | Count |")
    a(f"|---|---|")
    for level in ["Critical", "High", "Medium", "Low"]:
        count = cm["risk_levels"].get(level, 0)
        a(f"| {level} | {count} |")
    a(f"")
    a(f"**Changes by Type:**")
    a(f"")
    a(f"| Change Type | Count |")
    a(f"|---|---|")
    for ctype, count in sorted(cm["change_types"].items(), key=lambda x: -x[1]):
        a(f"| {ctype} | {count} |")
    a(f"")

    # ── Access Rights Section
    a(f"## 🔑 Access Rights & RBAC")
    a(f"")
    a(f"- **Total roles defined:** {am['total']}")
    a(f"- **Active roles:** {am['active']}")
    a(f"- **Roles with current review:** {am['active'] - len(am['overdue_review'])} / {am['active']}")
    a(f"")
    if am["overdue_review"]:
        a(f"> ⚠️ **Action Required:** The following roles have overdue access reviews: `{', '.join(am['overdue_review'])}`")
    else:
        a(f"> ✅ All active roles have a current access review on record.")
    a(f"")

    # ── DR / Backup Section
    a(f"## 💾 DR / Backup Validation")
    a(f"")
    a(f"- **Total DR tests on record:** {dm['total_tests']}")
    a(f"- **Tests passed:** {dm['passed']} / {dm['total_tests']} ({dm['pass_rate']}%)")
    a(f"- **Last test date:** {dm['last_test_date']} ({dm['days_since_test']} days ago)")
    a(f"")
    if dm["rto_tests"]:
        a(f"**RTO Performance:**")
        a(f"")
        a(f"| System | RTO Target | RTO Actual | Met? |")
        a(f"|---|---|---|---|")
        for r in dm["rto_tests"]:
            met = "✅ Yes" if r["met"] else "❌ No"
            a(f"| {r['system']} | {r['target']}h | {r['actual']}h | {met} |")
        a(f"")

    # ── Risk Section
    a(f"## ⚠️ Risk Register Summary")
    a(f"")
    a(f"- **Total risks tracked:** {rm['total']}")
    a(f"- **Open risks:** {rm['open']}")
    a(f"- **Open CRITICAL risks:** {rm['critical_open']}")
    a(f"- **Open HIGH risks:** {rm['high_open']}")
    a(f"- **Mitigation plans overdue:** {len(rm['overdue_mitigation'])}")
    a(f"")
    a(f"**Open Risks by Rating:**")
    a(f"")
    a(f"| Rating | Open Count |")
    a(f"|---|---|")
    for rating in ["Critical", "High", "Medium", "Low"]:
        count = rm["by_rating"].get(rating, 0)
        a(f"| {rating} | {count} |")
    a(f"")
    if rm["overdue_mitigation"]:
        a(f"> ⚠️ **Mitigation plans past target date:** `{', '.join(rm['overdue_mitigation'])}`")
    a(f"")

    # ── Action Items
    a(f"---")
    a(f"")
    a(f"## 📋 Action Items for This Period")
    a(f"")
    action_num = 1

    if fm["overdue_review"]:
        a(f"{action_num}. **Firewall rule review:** Retire or renew expired active rules: {fm['overdue_review']}")
        action_num += 1

    if am["overdue_review"]:
        a(f"{action_num}. **Access rights review:** Conduct overdue access review for roles: {am['overdue_review']}")
        action_num += 1

    if rm["critical_open"] > 0:
        a(f"{action_num}. **Risk mitigation:** {rm['critical_open']} CRITICAL risk(s) require immediate attention — review risk register")
        action_num += 1

    if rm["overdue_mitigation"]:
        a(f"{action_num}. **Overdue mitigations:** Update or escalate: {rm['overdue_mitigation']}")
        action_num += 1

    if dm["days_since_test"] and dm["days_since_test"] > 35:
        a(f"{action_num}. **DR testing:** Last backup test was {dm['days_since_test']} days ago — schedule monthly validation")
        action_num += 1

    if fm["permit_any_rules"]:
        a(f"{action_num}. **Firewall hygiene:** Review broad-scope permit rules with 'Any' source or destination: {fm['permit_any_rules']}")
        action_num += 1

    if action_num == 1:
        a(f"No outstanding action items. All governance metrics are within acceptable thresholds.")
    a(f"")

    # ── Footer
    a(f"---")
    a(f"")
    a(f"*Dashboard generated automatically from governance-data/ registers.*  ")
    a(f"*All data is fictional — created for portfolio demonstration purposes.*")
    a(f"")

    return "\n".join(lines)


# ─── Entry Point ───────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="NAM Governance Dashboard Generator"
    )
    parser.add_argument(
        "--output",
        default=str(REPORTS_DIR / REPORT_FILENAME),
        help="Output file path (default: reports/governance-dashboard-YYYY-MM.md)"
    )
    args = parser.parse_args()

    print(f"NAM Infrastructure Governance Dashboard Generator")
    print(f"Generating report for: {REPORT_MONTH}")
    print(f"Reading registers from: {DATA_DIR}")
    print()

    # Load all registers
    vlans = load_csv("vlan-matrix.csv")
    rules = load_csv("firewall-rule-register.csv")
    changes = load_csv("change-tracker.csv")
    roles = load_csv("access-rights-matrix.csv")
    dr_tests = load_csv("dr-backup-checklist.csv")
    risks = load_csv("risk-register.csv")

    print(f"  Loaded: {len(vlans)} VLANs, {len(rules)} FW rules, {len(changes)} changes,")
    print(f"          {len(roles)} roles, {len(dr_tests)} DR tests, {len(risks)} risks")
    print()

    # Generate report
    report = generate_markdown_report(vlans, rules, changes, roles, dr_tests, risks)

    # Write output
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(report)

    print(f"  ✅ Dashboard written to: {output_path}")
    print()


if __name__ == "__main__":
    main()
