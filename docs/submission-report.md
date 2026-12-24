# CloudBank Analytics — Project submission report

## Project title

Cloud-hosted Banking Data Analytics and Reporting System on AWS using EC2, DynamoDB, IAM Integration

## Problem statement

Disconnected banking records make it difficult to review account activity and prepare reports. CloudBank Analytics demonstrates a central dashboard for fictional accounts, ledger entries and transaction totals.

## Implemented application

The responsive Flask interface supports account creation, deposits, withdrawals, transfers, history and CSV export. Amounts use integer cents. Local transactions use SQLite. The optional DynamoDB adapter groups balance changes and ledger records into a transaction. The optional SNS integration attempts to publish an event after a successful cloud transaction.

## Architecture

Browser → Flask → SQLite (local mode) or DynamoDB (cloud mode)

Cloud transaction → SNS topic (when configured)

The application currently presents shared accounts. Customer login and session isolation are not implemented. The application should remain local and use fictional data.

## Data model

Users uses user_id as its partition key and stores the name and balance in cents. Transactions uses transaction_id as its partition key and stores the account ID, type, amount and UTC timestamp. Proposed indexes are defined in table_definitions.py.

## Validation results

The local automated suite passed 11 tests during preparation. The suite covers account creation, dashboard rendering, transfers, insufficient funds, amount validation and CSV export. Two tests use simulated AWS calls to check transaction request construction and SNS publishing. These tests do not verify a live AWS environment. See local-test-results.xml for the recorded test run.

## Deliverable status

| Requirement | Status |
| --- | --- |
| Flask interface and banking operations | Implemented locally |
| Analytics and CSV reporting | Implemented locally |
| DynamoDB integration | Adapter and table definitions included, live validation pending |
| SNS notifications | Publishing code included, delivery pending |
| Customer authentication | Incomplete |
| IAM and EC2 environment | Incomplete |
| Deployed application URL | Unavailable |
| Troven Labs evidence | Unavailable |
| Repository and video links | Unavailable |

## Limitations

This is a classroom application and has not been deployed to AWS. The dashboard scans tables in cloud mode and is intended for small datasets. SNS failures are logged after a transaction and do not reverse it. No real banking information should be entered.

## Included files

README.md contains local run instructions. The tests directory contains automated checks. The cloud environment record lists outstanding evidence. The demonstration script provides a local walkthrough.
