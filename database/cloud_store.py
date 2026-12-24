"""AWS data adapter for the classroom demo."""
import os
import uuid
from datetime import datetime, timezone

import boto3
from boto3.dynamodb.types import TypeSerializer
from botocore.exceptions import ClientError


class CloudStore:
    def __init__(self):
        self.users_name = os.environ.get("USERS_TABLE", "Users")
        self.tx_name = os.environ.get("TRANSACTIONS_TABLE", "Transactions")
        self.ddb = boto3.client("dynamodb")
        resource = boto3.resource("dynamodb")
        self.users = resource.Table(self.users_name)
        self.transactions = resource.Table(self.tx_name)
        self.serializer = TypeSerializer()

    def item(self, values):
        return {key: self.serializer.serialize(value) for key, value in values.items()}

    @staticmethod
    def scan(table):
        result = []
        response = table.scan()
        result.extend(response["Items"])
        while "LastEvaluatedKey" in response:
            response = table.scan(ExclusiveStartKey=response["LastEvaluatedKey"])
            result.extend(response["Items"])
        return result

    def create_account(self, name):
        self.users.put_item(Item={"user_id": str(uuid.uuid4()), "name": name, "balance": 0})

    def overview(self):
        users = self.scan(self.users)
        names = {u["user_id"]: u["name"] for u in users}
        rows = self.scan(self.transactions)
        for row in rows:
            row["name"] = names.get(row["user_id"], "Unknown")
        rows.sort(key=lambda r: r["created_at"], reverse=True)
        totals = {}
        for row in rows:
            entry = totals.setdefault(row["kind"], {"kind": row["kind"], "count": 0, "amount": 0})
            entry["count"] += 1
            entry["amount"] += row["amount"]
        return sorted(users, key=lambda u: u["name"]), rows, list(totals.values())

    def transact(self, user, kind, amount, peer=None):
        if kind not in ("deposit", "withdrawal", "transfer") or amount <= 0:
            raise ValueError("Invalid transaction.")
        if kind == "transfer" and (not peer or peer == user):
            raise ValueError("Choose another existing account.")
        def update(uid, sign):
            condition = "attribute_exists(user_id)" if sign == "+" else "attribute_exists(user_id) AND balance >= :amount"
            return {"Update": {"TableName": self.users_name, "Key": self.item({"user_id": uid}),
                    "UpdateExpression": "SET balance = balance " + sign + " :amount",
                    "ConditionExpression": condition,
                    "ExpressionAttributeValues": self.item({":amount": amount})}}
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        def entry(uid, label, other):
            row = {"transaction_id": str(uuid.uuid4()), "user_id": uid, "kind": label,
                   "amount": amount, "created_at": now}
            if other:
                row["peer"] = other
            return {"Put": {"TableName": self.tx_name, "Item": self.item(row)}}
        actions = [update(user, "+" if kind == "deposit" else "-"), entry(user, kind, peer)]
        if kind == "transfer":
            actions.extend([update(peer, "+"), entry(peer, "transfer received", user)])
        try:
            self.ddb.transact_write_items(TransactItems=actions)
        except ClientError as exc:
            if exc.response["Error"]["Code"] == "TransactionCanceledException":
                raise ValueError("Account unavailable or insufficient balance.") from exc
            raise


def notify(kind, amount):
    topic = os.environ.get("SNS_TOPIC_ARN")
    if not topic:
        return
    try:
        label = "Review requested" if amount >= int(os.environ.get("ALERT_THRESHOLD_CENTS", "100000")) else "Banking event"
        boto3.client("sns").publish(TopicArn=topic, Subject="CloudBank demo event",
                                  Message=f"{label}: {kind}, amount {amount} cents.")
    except Exception:
        import logging
        logging.getLogger(__name__).exception("Notification failed after transaction was recorded")
