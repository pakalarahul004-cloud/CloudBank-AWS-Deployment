import importlib
import pytest


@pytest.fixture
def bank(tmp_path, monkeypatch):
    from backend import app
    monkeypatch.setattr(app, "DB", tmp_path / "test.sqlite3")
    monkeypatch.setattr(app, "cloud", None)
    app.app.config.update(TESTING=True)
    return app


def accounts(bank):
    client = bank.app.test_client()
    client.post("/accounts", data={"name": "Alex"})
    client.post("/accounts", data={"name": "Sam"})
    with bank.connect() as db:
        return [r["user_id"] for r in db.execute("SELECT * FROM users ORDER BY name")]


def test_transfer(bank):
    a, b = accounts(bank)
    bank.transact(a, "deposit", 10000)
    bank.transact(a, "transfer", 2500, b)
    with bank.connect() as db:
        assert [r[0] for r in db.execute("SELECT balance FROM users ORDER BY name")] == [7500, 2500]
        assert db.execute("SELECT COUNT(*) FROM transactions").fetchone()[0] == 3


def test_overdraft_rolls_back(bank):
    a, b = accounts(bank)
    with pytest.raises(ValueError):
        bank.transact(a, "transfer", 1, b)
    with bank.connect() as db:
        assert db.execute("SELECT COUNT(*) FROM transactions").fetchone()[0] == 0


def test_dashboard(bank):
    accounts(bank)
    assert bank.app.test_client().get("/").status_code == 200


@pytest.mark.parametrize("value", ["", "-1", "NaN", "0", "1.001"])
def test_invalid_amount(bank, value):
    with pytest.raises(ValueError):
        bank.cents(value)
