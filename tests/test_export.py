from backend import app


def test_csv_export(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "DB", tmp_path / "export.sqlite3")
    monkeypatch.setattr(app, "cloud", None)
    response = app.app.test_client().get("/reports/transactions.csv")
    assert response.status_code == 200
    assert response.mimetype == "text/csv"
    assert response.data.startswith(b"transaction_id,user_id,kind,amount_cents,created_at")
