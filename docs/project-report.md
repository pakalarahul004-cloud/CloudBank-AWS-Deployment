# CloudBank Analytics project report

## Purpose

Demonstrate fictional banking activity and reporting using Flask and cloud data services. The dashboard presents account balances, ledger entries and totals by transaction type.

## Data flow

The browser submits an account or transaction form. Flask records the operation in the selected backend. Transfers update both balances and create ledger entries together. In cloud mode, the application attempts to publish an SNS notification after the database operation.

## Milestone status

| Milestone | Status |
| --- | --- |
| Flask application | Local classroom prototype implemented |
| AWS environment | Pending Troven Labs access and evidence |
| DynamoDB and SNS | Adapter implemented, live validation pending |
| EC2 and IAM | Pending |
| Deployment | Pending |
| Testing and delivery | Local tests included, cloud validation and submission evidence pending |

## Validation checklist

- Create fictional accounts and review the dashboard.
- Deposit and withdraw funds, checking the resulting balance.
- Transfer between two accounts and check both ledger entries.
- Attempt an overdraft and confirm balances remain unchanged.
- In an approved cloud environment, record the selected region, resource names, successful data operations and notification delivery.
- Record deployment availability and capture evidence for mentor review.

## Limitations

The prototype has no customer authentication or session isolation. The cloud dashboard scans tables and is intended only for small datasets. Notifications are best effort. No live cloud testing or deployment evidence is included.
