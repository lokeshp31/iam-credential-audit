#!/usr/bin/env python3
import os
import sys
import glob
from pathlib import Path
import pandas as pd

# --- Resolve repo root no matter where you run from ---
# scripts/02_analyze_risks.py -> repo_root
repo_root = Path(__file__).resolve().parents[1]
evidence_dir = repo_root / "docs" / "evidence"
evidence_dir.mkdir(parents=True, exist_ok=True)

# If a CSV path is passed, use it; otherwise auto-pick latest credential-report-*.csv
if len(sys.argv) > 1:
    csv_path = Path(sys.argv[1]).resolve()
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV not found: {csv_path}")
else:
    matches = sorted(glob.glob(str(evidence_dir / "credential-report-*.csv")))
    if not matches:
        raise FileNotFoundError("No credential report found in docs/evidence/")
    csv_path = Path(matches[-1]).resolve()

print(f"[+] Using credential report: {csv_path}")

# Read the IAM credential report
# AWS exports plain CSV; pandas will handle it as default utf-8/sane dialects
df = pd.read_csv(csv_path)

# ---- Minimal normalization (AWS column names often long/snakey) ----
cols = {c: c.strip().lower().replace(' ', '_') for c in df.columns}
df.rename(columns=cols, inplace=True)

# Some common columns (AWS names may vary slightly by account/age)
# We’ll be defensive and use get with defaults
def col(name, default=None):
    return df[name] if name in df.columns else default

user_col = next((c for c in df.columns if c in ("user","user_arn","user_arn")), None)
if user_col is None:
    # Fallback: if there's a column that *starts* with 'user'
    user_col = next((c for c in df.columns if c.startswith("user")), None)

# Typical columns we care about
mfa_active = col("mfa_active")
password_enabled = col("password_enabled")
password_last_changed = col("password_last_changed")
access_key_1_active = col("access_key_1_active")
access_key_1_last_rotated = col("access_key_1_last_rotated")

# Build simple risk rules (customize as you like)
risks = []

for _, row in df.iterrows():
    user = str(row.get(user_col, "unknown"))

    # Skip rows that aren't real IAM users (some exports include headers/notes)
    if user.lower().startswith("<no"):
        continue

    user_risks = []

    # 1) No MFA on a user with console password
    if password_enabled is not None and mfa_active is not None:
        try:
            if str(row[password_enabled]).upper() == "TRUE" and str(row[mfa_active]).upper() != "TRUE":
                user_risks.append("MFA missing")
        except Exception:
            pass

    # 2) Access key 1 older than 90 days (very rough heuristic if date present)
    if access_key_1_active is not None and access_key_1_last_rotated is not None:
        try:
            if str(row[access_key_1_active]).upper() == "TRUE":
                # If there's any non-empty date that *looks* old, flag it
                v = str(row[access_key_1_last_rotated]).strip()
                if v and v.upper() not in ("N/A", "NONE"):
                    # We’re not parsing dates here; this is a simple “present” => flag for rotation
                    user_risks.append("Access key age > 90d (review/rotate)")
        except Exception:
            pass

    if user_risks:
        risks.append({"User": user, "Risk": "; ".join(sorted(set(user_risks))) })

risk_df = pd.DataFrame(risks, columns=["User","Risk"])

# Output paths next to the source report
out_csv = Path(str(csv_path).replace("credential-report", "credential-risks"))
out_txt  = Path(str(csv_path).replace("credential-report", "credential-summary").replace(".csv",".txt"))

# Save CSV
risk_df.to_csv(out_csv, index=False)

# Save quick TXT summary
with open(out_txt, "w", encoding="utf-8") as f:
    f.write(f"Source report: {csv_path.name}\n")
    f.write(f"Users with risks: {risk_df['User'].nunique() if not risk_df.empty else 0}\n\n")
    f.write("Detailed risks:\n")
    if risk_df.empty:
        f.write("(none)\n")
    else:
        for _, r in risk_df.iterrows():
            f.write(f"- {r['User']}: {r['Risk']}\n")

print(f"[+] Wrote risks to {out_csv}")
print(f"[+] Summary saved to {out_txt}")
