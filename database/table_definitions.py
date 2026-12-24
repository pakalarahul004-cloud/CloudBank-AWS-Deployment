"""Print DynamoDB table definitions as JSON for review. Does not contact AWS."""
import json
import os

users = {
    "TableName": os.environ.get("USERS_TABLE", "Users"),
    "BillingMode": "PAY_PER_REQUEST",
    "AttributeDefinitions": [{"AttributeName": "user_id", "AttributeType": "S"}],
    "KeySchema": [{"AttributeName": "user_id", "KeyType": "HASH"}],
}
transactions = {
    "TableName": os.environ.get("TRANSACTIONS_TABLE", "Transactions"),
    "BillingMode": "PAY_PER_REQUEST",
    "AttributeDefinitions": [
        {"AttributeName": name, "AttributeType": "S"}
        for name in ("transaction_id", "user_id", "created_at", "kind")
    ],
    "KeySchema": [{"AttributeName": "transaction_id", "KeyType": "HASH"}],
    "GlobalSecondaryIndexes": [
        {"IndexName": index, "KeySchema": [
            {"AttributeName": key, "KeyType": "HASH"},
            {"AttributeName": "created_at", "KeyType": "RANGE"}],
         "Projection": {"ProjectionType": "ALL"}}
        for index, key in (("UserTimeIndex", "user_id"), ("KindTimeIndex", "kind"))
    ],
}
if __name__ == "__main__":
    print(json.dumps([users, transactions], indent=2))
