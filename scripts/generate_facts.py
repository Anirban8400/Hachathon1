import csv
from pathlib import Path

# Create metadata directory
metadata_dir = Path("data/metadata")
metadata_dir.mkdir(parents=True, exist_ok=True)

# Document inventory
documents = [
    ("account_access_v1.pdf", "Account Access Guide", "v1.0", "2025-01-01"),
    ("account_access_v2.pdf", "Account Access Guide", "v2.0", "2026-03-01"),
    ("password_mfa_faq.html", "Password and MFA FAQ", "", ""),
    ("configuration_manual.pdf", "Configuration Manual", "v2.0", "2026-03-01"),
    ("sso_setup.md", "Single Sign-On Setup", "v2.0", "2026-03-01"),
    ("billing_policy_2026.pdf", "Billing Policy", "", "2026-01-01"),
    ("billing_faq.html", "Billing FAQ", "", "2025-06-01"),
    ("usage_limits.md", "Usage Limits", "v2.0", "2026-03-01"),
    ("staging_guide.md", "Staging Guide", "v2.0", "2026-03-01"),
    ("release_notes_v2.1.txt", "Release Notes", "v2.1", "2026-06-01"),
    ("troubleshooting.html", "Troubleshooting Guide", "v2.0", "2026-03-01"),
    ("error_codes.txt", "Error Code Reference", "v2.0", "2026-03-01"),
]

# Format:
# Document number, Section, Fact, Value, Scope, Conflict ID

records = [

    # Document 1 - Account Access V1
    (1, "Account suspension", "Failed login threshold",
     "5 consecutive failed attempts", "Local accounts", "C1"),

    (1, "Account suspension", "Automatic unlock delay",
     "30 minutes", "Local accounts", ""),

    (1, "User roles", "Viewer permission",
     "Read published articles", "Viewer", ""),

    # Document 2 - Account Access V2
    (2, "Sign-in security > Account lockout", "Failed login threshold",
     "3 consecutive failed attempts", "Local accounts", "C1"),

    (2, "Sign-in security > Account lockout", "Automatic unlock delay",
     "30 minutes", "Local accounts", ""),

    (2, "Sign-in security > Account lockout", "Manual unlock path",
     "Admin > Users > Unlock", "Administrator", ""),

    (2, "User roles", "Article publishing permission",
     "Editor or administrator", "Workspace", ""),

    (2, "User roles", "Role assignment permission",
     "Administrator only", "Workspace", ""),

    # Document 3 - Password and MFA
    (3, "Password expiry", "Password lifetime",
     "90 days", "Non-admin local users", "N1"),

    (3, "Password expiry", "Password lifetime",
     "60 days", "Local administrators", "N1"),

    (3, "Forgotten passwords", "Reset link validity",
     "15 minutes", "Local accounts", ""),

    (3, "Recovery codes", "Codes issued at enrollment",
     "8 codes", "MFA users", ""),

    (3, "Recovery codes", "Uses per recovery code",
     "1 use", "MFA users", ""),

    # Document 4 - Configuration Manual
    (4, "Security > Sessions", "Default idle timeout",
     "30 minutes", "Web console", "C4"),

    (4, "Security > Sessions", "Timeout settings path",
     "Admin > Security > Sessions", "Administrator", ""),

    (4, "Regional settings", "Default workspace time zone",
     "UTC", "New workspaces", ""),

    (4, "Notifications", "Weekly digest schedule",
     "Monday at 09:00 workspace time", "Subscribed users", ""),

    # Document 5 - SSO Setup
    (5, "Prerequisites", "Required role",
     "Administrator", "SSO setup", ""),

    (5, "Prerequisites", "Federation protocol",
     "SAML 2.0", "SSO setup", ""),

    (5, "Connect the identity provider", "Metadata file format",
     "XML", "SSO setup", ""),

    (5, "Connect the identity provider", "NameID mapping",
     "Work email address", "SSO setup", ""),

    (5, "Verify the connection", "Step before enforcing SSO",
     "Run Test sign-in successfully", "SSO setup", ""),

    # Document 6 - Billing Policy
    (6, "Refunds", "Refund request window",
     "14 calendar days from purchase", "Annual subscriptions", "C2"),

    (6, "Invoices", "Invoice download path",
     "Billing > Invoices > Download PDF", "Billing administrator", ""),

    (6, "Invoices", "Invoice payment term",
     "30 days from issue", "Invoiced accounts", ""),

    (6, "Refunds", "Refund destination",
     "Original payment method", "Approved refunds", ""),

    # Document 7 - Billing FAQ
    (7, "Can I get a refund?", "Refund request window",
     "30 calendar days from purchase", "Annual subscriptions", "C2"),

    (7, "Where are receipts sent?", "Receipt recipient",
     "Registered billing email", "Card payments", ""),

    (7, "When is my card charged?", "Renewal interval",
     "Monthly", "Monthly subscriptions", "N2"),

    (7, "When is my card charged?", "Renewal interval",
     "Yearly", "Annual subscriptions", "N2"),

    # Document 8 - Usage Limits
    (8, "API quotas", "API request limit",
     "600 requests per minute per workspace", "Production", "C3"),

    (8, "File uploads", "Maximum file size",
     "50 MB", "Production single upload", "C5"),

    (8, "Storage by plan", "Workspace storage",
     "10 GB", "Starter plan", "N3"),

    (8, "Storage by plan", "Workspace storage",
     "100 GB", "Pro plan", "N3"),

    (8, "API quotas", "Rate limit response",
     "HTTP 429", "Production", ""),

    # Document 9 - Staging Guide
    (9, "API testing", "API request limit",
     "100 requests per minute per workspace", "Staging", "C3"),

    (9, "Test data", "Workspace reset schedule",
     "Sunday at 02:00 UTC", "Staging", ""),

    (9, "Test data", "Permitted test records",
     "Synthetic records only", "Staging", ""),

    (9, "Email testing", "Outbound email destination",
     "Test inbox", "Staging", ""),

    # Document 10 - Release Notes
    (10, "File uploads", "Maximum file size",
     "100 MB", "Production single upload", "C5"),

    (10, "Exports", "New export format",
     "CSV", "Audit logs", ""),

    (10, "Bug fixes", "Resolved billing issue",
     "Duplicate invoice emails on renewal", "Annual subscriptions", ""),

    # Document 11 - Troubleshooting
    (11, "Unexpected sign-outs", "Default idle timeout",
     "60 minutes", "Web console", "C4"),

    (11, "Missing reset email", "First check",
     "Inspect the spam folder", "Local accounts", ""),

    (11, "Sign-in loop", "First check",
     "Compare NameID with the work email", "SSO users", ""),

    (11, "Throttled requests", "Retry guidance",
     "Wait for the Retry-After interval", "Production API", ""),

    # Document 12 - Error Codes
    (12, "ND-403", "Error meaning",
     "Insufficient permissions", "ND-403", ""),

    (12, "ND-403", "Recommended action",
     "Ask an administrator to review your role", "ND-403", ""),

    (12, "ND-413", "Error meaning",
     "Upload exceeds the file size limit", "ND-413", ""),

    (12, "ND-429", "Error meaning",
     "API request quota exceeded", "ND-429", ""),
]

# Generate structured facts
facts = []

for i, record in enumerate(records, start=1):

    doc_id, section, fact, value, scope, pair_id = record

    filename, topic, version, date = documents[doc_id - 1]

    facts.append([
        f"F{i:03d}",
        topic,
        fact,
        value,
        filename,
        section,
        version,
        date,
        scope,
        pair_id
    ])

# Validate dataset
assert len(facts) == 50
assert len(documents) == 12

pairs = {row[9] for row in facts if row[9]}

assert pairs == {
    "C1", "C2", "C3", "C4", "C5",
    "N1", "N2", "N3"
}

for pair in pairs:
    matching = [row for row in facts if row[9] == pair]
    assert len(matching) == 2
    assert matching[0][2] == matching[1][2]
    assert matching[0][3] != matching[1][3]

# Save facts.csv
with open(metadata_dir / "facts.csv", "w",
          newline="", encoding="utf-8-sig") as file:

    writer = csv.writer(file, lineterminator="\n")

    writer.writerow([
        "fact_id",
        "topic",
        "fact",
        "value",
        "document",
        "section",
        "version",
        "date",
        "scope",
        "pair_id"
    ])

    writer.writerows(facts)

# Save documents.csv
with open(metadata_dir / "documents.csv", "w",
          newline="", encoding="utf-8-sig") as file:

    writer = csv.writer(file, lineterminator="\n")

    writer.writerow([
        "document",
        "title",
        "version",
        "date"
    ])

    writer.writerows(documents)

print("Dataset generated successfully!")
print(f"Total facts: {len(facts)}")
print(f"Total documents: {len(documents)}")
print("Conflict scenarios: 5")
print("False conflict scenarios: 3")
print("Saved to data/metadata/")