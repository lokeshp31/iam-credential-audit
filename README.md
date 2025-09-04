IAM Credential & Key Rotation Audit (AWS)

This project shows how I built a small automation to audit AWS IAM user credentials and highlight security risks. It pulls the official AWS Credential Report, checks for common issues (like missing MFA or old access keys), and then generates a clean report that’s easy to share.

What the project does

Automatically generates the AWS Credential Report

Flags risky situations:

Console users without MFA

Passwords older than 90 days

Access keys not rotated in 90+ days

Access keys that haven’t been used recently

Produces clear evidence files (CSV + TXT) you can hand to auditors or use in interviews

How to run it
# Configure AWS CLI
aws configure --profile iam-labs

# Install requirements
python -m pip install boto3 pandas

# Step 1: Generate the credential report
bash scripts/01_generate_credential_report.sh

# Step 2: Analyze risks
python scripts/02_analyze_risks.py


The output files go into docs/evidence/:

credential-report-YYYY-MM-DD.csv → raw AWS credential data

credential-risks-YYYY-MM-DD.csv → filtered risks only

credential-summary-YYYY-MM-DD.txt → quick text summary

Screenshots included

IAM Console → Credential Report page (account ID masked)

Risk CSV opened in Excel

Terminal output after running both scripts

Why this matters

IAM and security teams regularly need to ensure that:
✔️ MFA is enforced
✔️ Passwords are rotated
✔️ Access keys are managed properly

This simple automation demonstrates how to take an AWS-native report, analyze it with Python, and present the results in a way that’s useful for compliance, security audits, or interview discussions.