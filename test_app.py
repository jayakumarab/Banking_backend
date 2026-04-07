import pytest
from app import app, users, transactions, loans, daily_limit

# -------------------------------
# Setup client
# -------------------------------
@pytest.fixture
def client():
    app.config['TESTING'] = True
    return app.test_client()


# -------------------------------
# Clear all data before each test
# -------------------------------
@pytest.fixture(autouse=True)
def clear_data():
    users.clear()
    transactions.clear()
    loans.clear()
    daily_limit.clear()


# -------------------------------
# Create Account
# -------------------------------
def test_create_account(client):
    res = client.post('/create', json={
        "user_id": "1",
        "name": "Jaya"
    })
    assert res.status_code == 200
    assert res.get_json()["message"] == "Account created"


# -------------------------------
# Deposit
# -------------------------------
def test_deposit(client):
    client.post('/create', json={"user_id": "1", "name": "Jaya"})

    res = client.post('/deposit', json={
        "user_id": "1",
        "amount": 1000
    })
    assert res.get_json()["balance"] == 1000


# -------------------------------
# Withdraw
# -------------------------------
def test_withdraw(client):
    client.post('/create', json={"user_id": "1", "name": "Jaya"})
    client.post('/deposit', json={"user_id": "1", "amount": 1000})

    res = client.post('/withdraw', json={
        "user_id": "1",
        "amount": 500
    })
    assert res.get_json()["balance"] == 500


# -------------------------------
# Daily Limit
# -------------------------------
def test_daily_limit(client):
    client.post('/create', json={"user_id": "1", "name": "Jaya"})
    client.post('/deposit', json={"user_id": "1", "amount": 10000})

    res = client.post('/withdraw', json={
        "user_id": "1",
        "amount": 6000
    })
    assert "Daily limit exceeded" in res.get_json()["message"]


# -------------------------------
# Transfer
# -------------------------------
def test_transfer(client):
    client.post('/create', json={"user_id": "1", "name": "Jaya"})
    client.post('/create', json={"user_id": "2", "name": "Ram"})

    client.post('/deposit', json={"user_id": "1", "amount": 2000})

    res = client.post('/transfer', json={
        "sender_id": "1",
        "receiver_id": "2",
        "amount": 500
    })
    assert res.get_json()["message"] == "Transfer successful"


# -------------------------------
# Lock Account
# -------------------------------
def test_lock_account(client):
    client.post('/create', json={"user_id": "1", "name": "Jaya"})

    client.post('/lock/1')

    res = client.post('/deposit', json={
        "user_id": "1",
        "amount": 100
    })

    assert "Account locked" in res.get_json()["message"]


# -------------------------------
# Loan Apply
# -------------------------------
def test_apply_loan(client):
    client.post('/create', json={"user_id": "1", "name": "Jaya"})

    res = client.post('/loan/apply', json={
        "user_id": "1",
        "amount": 5000
    })

    assert res.get_json()["message"] == "Loan applied"


# -------------------------------
# Loan Approve (Admin)
# -------------------------------
def test_approve_loan(client):
    client.post('/create', json={
        "user_id": "admin",
        "name": "Admin",
        "role": "admin"
    })

    client.post('/create', json={"user_id": "1", "name": "Jaya"})
    client.post('/loan/apply', json={"user_id": "1", "amount": 5000})

    res = client.post('/loan/approve', json={
        "admin_id": "admin",
        "user_id": "1"
    })

    assert res.get_json()["message"] == "Loan approved"


# -------------------------------
# EMI
# -------------------------------
def test_emi(client):
    res = client.post('/emi', json={
        "amount": 1000,
        "rate": 5,
        "time": 1
    })

    assert res.get_json()["emi"] == 50


# -------------------------------
# Total Balance
# -------------------------------
def test_total_balance(client):
    client.post('/create', json={"user_id": "1", "name": "Jaya"})
    client.post('/deposit', json={"user_id": "1", "amount": 1000})

    res = client.get('/total')

    assert res.get_json()["total_bank_balance"] == 1000