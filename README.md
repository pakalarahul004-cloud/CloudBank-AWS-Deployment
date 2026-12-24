# Cloud-hosted Banking Data Analytics and Reporting System on AWS using EC2, DynamoDB, IAM Integration

CloudBank Analytics is a classroom prototype for fictional banking data. It includes a responsive Flask dashboard, account creation, deposits, withdrawals, transfers, transaction history, activity totals, a local SQLite backend and an optional DynamoDB adapter with SNS event publishing.

## Run locally

Install Python 3.11 or later. In this folder run the following PowerShell commands.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m backend.app
```

Open http://127.0.0.1:5000. Create two fictional accounts, deposit funds, and try a transfer. Amounts are stored as integer cents. Use Ctrl+C to stop the application.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## AWS integration

The optional adapter expects two existing DynamoDB tables in the same AWS region.

| Table | Partition key | Suggested index |
| --- | --- | --- |
| Users | user_id (String) | None required |
| Transactions | transaction_id (String) | user_id (String) and created_at (String) |

The dashboard currently scans both tables for a small classroom dataset. The suggested index is available for future account-history queries. The adapter uses boto3's standard environment discovery for the AWS region and credentials.

For an authorized, prepared environment, set BANK_BACKEND to dynamodb, AWS_DEFAULT_REGION to the selected region, USERS_TABLE and TRANSACTIONS_TABLE to the table names, and SNS_TOPIC_ARN to an existing topic ARN if notifications are desired. ALERT_THRESHOLD_CENTS defaults to 100000. SNS publication occurs after a successful transaction. A delivery failure is logged and does not reverse the transaction. Confirm email subscriptions in the service separately.

## Architecture

Browser → Flask → SQLite locally or DynamoDB in the optional AWS mode. Successful cloud transactions can publish an event to SNS. DynamoDB transactions group balance changes and ledger entries.

## Scope and limitations

This is a shared, local classroom demonstration. It lacks customer registration with credentials, login, session isolation and production safeguards. Do not use real financial information or expose it publicly. AWS resources have not been created or verified. EC2 deployment, IAM configuration, security groups, live SNS email delivery, Troven Labs evidence, a repository link and a demonstration video remain outstanding. AWS usage may incur charges.

## Project materials

See docs/project-report.md for the milestone status, architecture and validation checklist. The automated tests cover the local backend and simulated AWS calls.

## References

- https://docs.aws.amazon.com/boto3/latest/reference/services/dynamodb/client/transact_write_items.html
- https://docs.aws.amazon.com/boto3/latest/reference/services/sns/client/publish.html

## Additional materials

- `table_definitions.py` prints the proposed DynamoDB table definitions.
- `docs/cloud-environment.md` records outstanding cloud evidence.
- `docs/demo-script.md` provides a walkthrough for recording.
- The dashboard exports transaction history as CSV.

Cloud adapter tests use mocked AWS calls. They do not establish live AWS connectivity or notification delivery.


## Project folders

- frontend/templates contains the HTML page.
- frontend/static contains the stylesheet.
- backend contains the Flask application and routes.
- database contains the DynamoDB adapter, table definitions and local SQLite schema.
- tests contains automated checks.
- docs contains reports and project notes.

Run commands from the project root. The local SQLite database is created there on first use.
