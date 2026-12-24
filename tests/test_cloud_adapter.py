from unittest.mock import Mock, patch
from boto3.dynamodb.types import TypeSerializer
from database.cloud_store import CloudStore, notify


def test_transfer_groups_balance_and_ledger_updates():
    store = CloudStore.__new__(CloudStore)
    store.users_name = "Users"
    store.tx_name = "Transactions"
    store.ddb = Mock()
    store.serializer = TypeSerializer()
    store.transact("a", "transfer", 250, "b")
    actions = store.ddb.transact_write_items.call_args.kwargs["TransactItems"]
    assert [next(iter(action)) for action in actions] == ["Update", "Put", "Update", "Put"]


def test_notification_uses_topic(monkeypatch):
    monkeypatch.setenv("SNS_TOPIC_ARN", "example-topic")
    with patch("database.cloud_store.boto3.client") as client:
        notify("deposit", 500)
        assert client.return_value.publish.call_args.kwargs["TopicArn"] == "example-topic"
