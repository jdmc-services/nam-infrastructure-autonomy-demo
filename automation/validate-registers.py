#!/usr/bin/env python3
"""
validate-registers.py
NAM Infrastructure Autonomy Demo — Governance Register Validator

Validates all CSV governance registers for completeness, consistency,
and required field compliance. Designed to run locally and via GitHub Actions.

Usage:
    python validate-registers.py [--strict] [--output json|text]

Exit codes:
    0 — All validations passed
    1 — One or more validation errors found (blocks CI/CD merge)
    2 — Script error (missing files, import failure)

Author: NAM Infrastructure Team (Portfolio Demo — All data fictional)
"""

import csv
import sys
import os
import json
import argparse
from pathlib import Path
from datetime import datetime, date
from collections import defaultdict

# ─── Configuration ────────────────────────────────────────────────────────────

BASE_DIR = Path(__file__).parent.parent / "governance-data"

REGISTERS = {
    "vlan-matrix": {
        "file": BASE_DIR / "vlan-matrix.csv",
        "required_fields": [
            "vlan_id", "vlan_name", "zone", "subnet_range",
            "purpose", "owner", "security_level", "status", "last_reviewed"
        ],
        "valid_statuses": ["Active", "Deprecated", "Reserved"],
        "valid_security_levels": ["Restricted", "High", "Standard", "Low", "Critical", "Untrusted"],
    },
    "firewall-rule-register": {
        "file": BASE_DIR / "firewall-rule-register.csv",
        "required_fields": [
            "rule_id", "rule_name", "status", "zone_src", "zone_dst",
            "protocol", "action", "business_justification",
            "approved_by", "implemented_date", "expiry_date",
            "last_reviewed", "risk_rating"
        ],
        "valid_statuses": ["Active", "Retired", "Pending", "Expired"],
        "valid_actions": ["Permit", "Deny"],
        "valid_risk_ratings": ["Low", "Medium", "High", "Critical"],
    },
    "switch-port-inventory": {
        "file": BASE_DIR / "switch-port-inventory.csv",
        "required_fields": [
            "switch_id", "switch_name", "location", "make_model",
            "port_number", "vlan_assigned", "port_mode",
            "port_status", "last_change_date", "changed_by"
        ],
        "valid_port_modes": ["Access", "Trunk", ""],
        "valid_port_statuses": ["Up", "Down", "Disabled", "Err-disabled"],
    },
    "access-rights-matrix": {
        "file": BASE_DIR / "access-rights-matrix.csv",
        "required_fields": [
            "role_id", "role_name", "description",
            "approved_by", "review_date", "next_review", "status"
        ],
        "valid_statuses": ["Active", "Inactive", "Under Review"],
    },
    "change-tracker": {
        "file": BASE_DIR / "change-tracker.csv",
        "required_fields": [
            "change_id", "change_date", "change_type", "risk_level",
            "title", "requested_by", "implemented_by", "approved_by",
            "status", "outcome", "registers_updated"
        ],
        "valid_risk_levels": ["Low", "Medium", "High", "Critical"],
        "valid_statuses": ["Completed", "In Progress", "Pending", "Rolled Back", "Cancelled"],
    },
    "dr-backup-checklist": {
        "file": BASE_DIR / "dr-backup-checklist.csv",
        "required_fields": [
            "test_id", "test_date", "test_type", "system_tested",
            "rto_target_hrs", "rpo_target_hrs",
            "restore_success", "tested_by", "next_test_date"
        ],
    },
    "risk-register": {
        "file": BASE_DIR / "risk-register.csv",
        "required_fields": [
            "risk_id", "risk_category", "risk_title", "risk_description",
            "likelihood", "impact", "risk_score", "risk_rating",
            "mitigation_status", "mitigation_owner", "target_date",
            "date_identified", "last_reviewed"
        ],
        "valid_risk_ratings": ["Low", "Medium", "High", "Critical"],
        "valid_likelihood": ["Low", "Medium", "High"],
        "valid_impact": ["Low", "Medium", "High", "Critical"],
        "valid_mitigation_statuses": ["Planned", "In Progress", "Completed", "Accepted", "Transferred"],
    },
}

# ─── Result Tracking ───────────────────────────────────────────────────────────

class ValidationResult:
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.passed = []
        self.register_results = defaultdict(lambda: {"errors": [], "warnings": [], "row_count": 0})

    def error(self, register, message):
        full = f"[{register}] ERROR: {message}"
        self.errors.append(full)
        self.register_results[register]["errors"].append(message)

    def warning(self, register, message):
        full = f"[{register}] WARNING: {message}"
        self.warnings.append(full)
        self.register_results[register]["warnings"].append(message)

    def ok(self, message):
        self.passed.append(message)

    @property
    def passed_count(self):
        return len(self.passed)

    @property
    def error_count(self):
        return len(self.errors)

    @property
    def warning_count(self):
        return len(self.warnings)

    @property
    def is_passing(self):
        return self.error_count == 0


# ─── Core Validators ──────────────────────────────────────────────────────────

def load_csv(filepath):
    """Load a CSV file and return list of dicts."""
    rows = []
    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows


def validate_required_fields(rows, required_fields, register_name, result):
    """Check that all required fields are present and non-empty."""
    for i, row in enumerate(rows, start=2):  # start=2 because row 1 is header
        for field in required_fields:
            if field not in row:
                result.error(register_name, f"Row {i}: Missing column '{field}'")
            elif not str(row[field]).strip():
                result.error(register_name, f"Row {i} (ID: {row.get(list(row.keys())[0], '?')}): Required field '{field}' is empty")


def validate_enum_field(rows, field, valid_values, register_name, result, allow_empty=False):
    """Validate that a field contains only allowed values."""
    if not valid_values:
        return
    for i, row in enumerate(rows, start=2):
        val = str(row.get(field, "")).strip()
        if allow_empty and not val:
            continue
        if val not in valid_values:
            result.error(
                register_name,
                f"Row {i}: Field '{field}' has invalid value '{val}'. "
                f"Allowed values: {valid_values}"
            )


def validate_date_field(rows, field, register_name, result, allow_empty=False):
    """Check that date fields are in YYYY-MM-DD format."""
    for i, row in enumerate(rows, start=2):
        val = str(row.get(field, "")).strip()
        if not val:
            if not allow_empty:
                result.error(register_name, f"Row {i}: Date field '{field}' is empty")
            continue
        # Accept "Permanent — reviewed quarterly" and similar non-date values in expiry fields
        if "Permanent" in val or "N/A" in val or "Not tested" in val:
            continue
        try:
            datetime.strptime(val, "%Y-%m-%d")
        except ValueError:
            result.error(
                register_name,
                f"Row {i}: Field '{field}' has invalid date format '{val}'. Expected YYYY-MM-DD"
            )


def validate_unique_ids(rows, id_field, register_name, result):
    """Check that ID fields are unique within a register."""
    seen = {}
    for i, row in enumerate(rows, start=2):
        val = str(row.get(id_field, "")).strip()
        if not val:
            continue
        if val in seen:
            result.error(
                register_name,
                f"Row {i}: Duplicate {id_field} '{val}' — first seen at row {seen[val]}"
            )
        else:
            seen[val] = i


def validate_numeric_range(rows, field, min_val, max_val, register_name, result):
    """Validate numeric fields fall within expected range."""
    for i, row in enumerate(rows, start=2):
        val = str(row.get(field, "")).strip()
        if not val or val == "N/A" or "Not tested" in val:
            continue
        try:
            n = float(val)
            if not (min_val <= n <= max_val):
                result.warning(
                    register_name,
                    f"Row {i}: Field '{field}' value {n} is outside expected range [{min_val}, {max_val}]"
                )
        except ValueError:
            result.error(
                register_name,
                f"Row {i}: Field '{field}' is not numeric: '{val}'"
            )


def check_expired_rules(rows, register_name, result):
    """Flag firewall rules with status Active but past expiry date."""
    today = date.today()
    for i, row in enumerate(rows, start=2):
        status = str(row.get("status", "")).strip()
        expiry = str(row.get("expiry_date", "")).strip()
        rule_id = str(row.get("rule_id", f"Row {i}")).strip()

        if status != "Active":
            continue
        if "Permanent" in expiry or not expiry:
            continue

        try:
            expiry_date = datetime.strptime(expiry, "%Y-%m-%d").date()
            if expiry_date < today:
                result.warning(
                    register_name,
                    f"Rule '{rule_id}': Status is Active but expiry date {expiry} has PASSED — "
                    f"review and retire or renew"
                )
        except ValueError:
            pass  # Already caught by date validator


def check_overdue_reviews(rows, date_field, register_name, result, max_days=90):
    """Flag records where the review date is older than max_days."""
    today = date.today()
    for i, row in enumerate(rows, start=2):
        val = str(row.get(date_field, "")).strip()
        record_id = str(row.get(list(row.keys())[0], f"Row {i}")).strip()
        if not val:
            continue
        try:
            review_date = datetime.strptime(val, "%Y-%m-%d").date()
            days_since = (today - review_date).days
            if days_since > max_days:
                result.warning(
                    register_name,
                    f"Record '{record_id}': Last reviewed {days_since} days ago ({val}) — "
                    f"review overdue (threshold: {max_days} days)"
                )
        except ValueError:
            pass


# ─── Register-Specific Validators ─────────────────────────────────────────────

def validate_vlan_matrix(rows, result):
    reg = "vlan-matrix"
    config = REGISTERS[reg]

    validate_required_fields(rows, config["required_fields"], reg, result)
    validate_unique_ids(rows, "vlan_id", reg, result)
    validate_enum_field(rows, "status", config["valid_statuses"], reg, result)
    validate_enum_field(rows, "security_level", config["valid_security_levels"], reg, result)
    validate_date_field(rows, "last_reviewed", reg, result)
    check_overdue_reviews(rows, "last_reviewed", reg, result, max_days=90)

    # Check VLAN IDs are numeric and in valid range
    for i, row in enumerate(rows, start=2):
        vlan_id = str(row.get("vlan_id", "")).strip()
        if vlan_id:
            try:
                n = int(vlan_id)
                if not (1 <= n <= 4094):
                    result.error(reg, f"Row {i}: VLAN ID {n} is outside valid range 1–4094")
            except ValueError:
                result.error(reg, f"Row {i}: VLAN ID '{vlan_id}' is not a valid integer")

    result.ok(f"[{reg}] Structural validation complete — {len(rows)} VLANs")


def validate_firewall_rules(rows, result):
    reg = "firewall-rule-register"
    config = REGISTERS[reg]

    validate_required_fields(rows, config["required_fields"], reg, result)
    validate_unique_ids(rows, "rule_id", reg, result)
    validate_enum_field(rows, "status", config["valid_statuses"], reg, result)
    validate_enum_field(rows, "action", config["valid_actions"], reg, result)
    validate_enum_field(rows, "risk_rating", config["valid_risk_ratings"], reg, result)
    validate_date_field(rows, "implemented_date", reg, result)
    validate_date_field(rows, "last_reviewed", reg, result)
    validate_date_field(rows, "expiry_date", reg, result, allow_empty=True)
    check_expired_rules(rows, reg, result)
    check_overdue_reviews(rows, "last_reviewed", reg, result, max_days=90)

    # Flag rules with "Any" in source or destination — potential over-permissive
    for i, row in enumerate(rows, start=2):
        rule_id = str(row.get("rule_id", f"Row {i}")).strip()
        action = str(row.get("action", "")).strip()
        src = str(row.get("src_ip_range", "")).strip()
        dst = str(row.get("dst_ip_range", "")).strip()
        port = str(row.get("port", "")).strip()

        if action == "Permit":
            if src.lower() == "any" and dst.lower() == "any":
                result.warning(reg, f"Rule '{rule_id}': Both source AND destination are 'Any' — review for least privilege")
            if port.lower() == "any":
                result.warning(reg, f"Rule '{rule_id}': Port is 'Any' — consider restricting to specific ports")

    result.ok(f"[{reg}] Structural validation complete — {len(rows)} rules")


def validate_switch_inventory(rows, result):
    reg = "switch-port-inventory"
    config = REGISTERS[reg]

    validate_required_fields(rows, config["required_fields"], reg, result)
    validate_enum_field(rows, "port_status", config["valid_port_statuses"], reg, result)
    validate_date_field(rows, "last_change_date", reg, result)

    # Warn on ports that are Up with no device documented
    for i, row in enumerate(rows, start=2):
        status = str(row.get("port_status", "")).strip()
        device = str(row.get("connected_device", "")).strip()
        vlan = str(row.get("vlan_assigned", "")).strip()
        switch = str(row.get("switch_id", "")).strip()
        port = str(row.get("port_number", "")).strip()

        if status == "Up" and not device:
            result.warning(
                reg,
                f"{switch} Port {port}: Status is Up but no connected device documented"
            )
        if status == "Up" and not vlan:
            result.warning(
                reg,
                f"{switch} Port {port}: Status is Up but no VLAN assigned"
            )

    result.ok(f"[{reg}] Structural validation complete — {len(rows)} ports")


def validate_access_rights(rows, result):
    reg = "access-rights-matrix"
    config = REGISTERS[reg]

    validate_required_fields(rows, config["required_fields"], reg, result)
    validate_unique_ids(rows, "role_id", reg, result)
    validate_enum_field(rows, "status", config["valid_statuses"], reg, result)
    validate_date_field(rows, "review_date", reg, result)
    validate_date_field(rows, "next_review", reg, result)
    check_overdue_reviews(rows, "review_date", reg, result, max_days=90)

    # Check next_review is in the future
    today = date.today()
    for i, row in enumerate(rows, start=2):
        role_id = str(row.get("role_id", f"Row {i}")).strip()
        next_rev = str(row.get("next_review", "")).strip()
        try:
            next_date = datetime.strptime(next_rev, "%Y-%m-%d").date()
            if next_date < today:
                result.warning(
                    reg,
                    f"Role '{role_id}': Next review date {next_rev} is in the past — review overdue"
                )
        except ValueError:
            pass

    result.ok(f"[{reg}] Structural validation complete — {len(rows)} roles")


def validate_change_tracker(rows, result):
    reg = "change-tracker"
    config = REGISTERS[reg]

    validate_required_fields(rows, config["required_fields"], reg, result)
    validate_unique_ids(rows, "change_id", reg, result)
    validate_enum_field(rows, "risk_level", config["valid_risk_levels"], reg, result)
    validate_enum_field(rows, "status", config["valid_statuses"], reg, result)
    validate_date_field(rows, "change_date", reg, result)

    result.ok(f"[{reg}] Structural validation complete — {len(rows)} changes")


def validate_dr_checklist(rows, result):
    reg = "dr-backup-checklist"
    config = REGISTERS[reg]

    validate_required_fields(rows, config["required_fields"], reg, result)
    validate_unique_ids(rows, "test_id", reg, result)
    validate_date_field(rows, "test_date", reg, result)
    validate_date_field(rows, "next_test_date", reg, result)
    validate_numeric_range(rows, "rto_target_hrs", 0, 72, reg, result)
    validate_numeric_range(rows, "rpo_target_hrs", 0, 168, reg, result)

    # Warn if no test in last 30 days
    today = date.today()
    recent_tests = []
    for row in rows:
        test_date_str = str(row.get("test_date", "")).strip()
        try:
            td = datetime.strptime(test_date_str, "%Y-%m-%d").date()
            recent_tests.append(td)
        except ValueError:
            pass

    if recent_tests:
        most_recent = max(recent_tests)
        days_since = (today - most_recent).days
        if days_since > 35:
            result.warning(
                reg,
                f"Most recent DR/backup test was {days_since} days ago ({most_recent}) — "
                f"monthly test cadence may be at risk"
            )

    result.ok(f"[{reg}] Structural validation complete — {len(rows)} test records")


def validate_risk_register(rows, result):
    reg = "risk-register"
    config = REGISTERS[reg]

    validate_required_fields(rows, config["required_fields"], reg, result)
    validate_unique_ids(rows, "risk_id", reg, result)
    validate_enum_field(rows, "risk_rating", config["valid_risk_ratings"], reg, result)
    validate_enum_field(rows, "likelihood", config["valid_likelihood"], reg, result)
    validate_enum_field(rows, "impact", config["valid_impact"], reg, result)
    validate_enum_field(rows, "mitigation_status", config["valid_mitigation_statuses"], reg, result)
    validate_date_field(rows, "date_identified", reg, result)
    validate_date_field(rows, "last_reviewed", reg, result)
    validate_date_field(rows, "target_date", reg, result)
    check_overdue_reviews(rows, "last_reviewed", reg, result, max_days=30)
    validate_numeric_range(rows, "risk_score", 1, 25, reg, result)

    # Count open Critical risks
    open_critical = [
        r for r in rows
        if str(r.get("risk_rating", "")).strip() == "Critical"
        and str(r.get("mitigation_status", "")).strip() not in ("Completed", "Accepted", "Transferred")
    ]
    if open_critical:
        result.warning(
            reg,
            f"{len(open_critical)} open CRITICAL risk(s) require immediate attention: "
            f"{[r.get('risk_id') for r in open_critical]}"
        )

    result.ok(f"[{reg}] Structural validation complete — {len(rows)} risks")


# ─── Main Orchestrator ────────────────────────────────────────────────────────

def run_validation(strict=False):
    result = ValidationResult()

    validators = [
        ("vlan-matrix", validate_vlan_matrix),
        ("firewall-rule-register", validate_firewall_rules),
        ("switch-port-inventory", validate_switch_inventory),
        ("access-rights-matrix", validate_access_rights),
        ("change-tracker", validate_change_tracker),
        ("dr-backup-checklist", validate_dr_checklist),
        ("risk-register", validate_risk_register),
    ]

    for reg_name, validator_fn in validators:
        config = REGISTERS[reg_name]
        filepath = config["file"]

        if not filepath.exists():
            result.error(reg_name, f"File not found: {filepath}")
            continue

        try:
            rows = load_csv(filepath)
            result.register_results[reg_name]["row_count"] = len(rows)
            if not rows:
                result.warning(reg_name, "File is empty or has no data rows")
                continue
            validator_fn(rows, result)
        except Exception as e:
            result.error(reg_name, f"Failed to process file: {e}")

    return result


def print_text_report(result):
    """Print a human-readable validation report."""
    divider = "─" * 70
    print()
    print("╔══════════════════════════════════════════════════════════════════════╗")
    print("║     NAM Infrastructure Governance — Register Validation Report       ║")
    print(f"║     Run date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}                               ║")
    print("╚══════════════════════════════════════════════════════════════════════╝")
    print()

    for reg_name, reg_result in result.register_results.items():
        row_count = reg_result["row_count"]
        errors = reg_result["errors"]
        warnings = reg_result["warnings"]
        status = "✅ PASS" if not errors else "❌ FAIL"
        print(f"  {status}  {reg_name}  ({row_count} records)")
        for e in errors:
            print(f"           ├─ ❌ {e}")
        for w in warnings:
            print(f"           ├─ ⚠️  {w}")
        if not errors and not warnings:
            print(f"           └─ No issues found")
        print()

    print(divider)
    print(f"  Total checks passed : {result.passed_count}")
    print(f"  Warnings            : {result.warning_count}")
    print(f"  Errors              : {result.error_count}")
    print()

    if result.is_passing:
        print("  ✅  ALL VALIDATIONS PASSED — Governance registers are clean.")
    else:
        print("  ❌  VALIDATION FAILED — Resolve errors above before merging.")
    print(divider)
    print()


def print_json_report(result):
    """Print a JSON-formatted validation report for CI/CD integration."""
    output = {
        "timestamp": datetime.now().isoformat(),
        "status": "PASS" if result.is_passing else "FAIL",
        "summary": {
            "checks_passed": result.passed_count,
            "warnings": result.warning_count,
            "errors": result.error_count,
        },
        "registers": {
            reg: {
                "row_count": data["row_count"],
                "status": "PASS" if not data["errors"] else "FAIL",
                "errors": data["errors"],
                "warnings": data["warnings"],
            }
            for reg, data in result.register_results.items()
        },
    }
    print(json.dumps(output, indent=2))


# ─── Entry Point ──────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="NAM Infrastructure Governance Register Validator"
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat warnings as errors (fails CI on warnings too)"
    )
    parser.add_argument(
        "--output",
        choices=["text", "json"],
        default="text",
        help="Output format (default: text)"
    )
    args = parser.parse_args()

    result = run_validation(strict=args.strict)

    if args.output == "json":
        print_json_report(result)
    else:
        print_text_report(result)

    # Exit code
    if args.strict and (result.error_count > 0 or result.warning_count > 0):
        sys.exit(1)
    elif result.error_count > 0:
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()
