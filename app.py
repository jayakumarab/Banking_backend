from flask import Flask, request, jsonify
from datetime import datetime

app = Flask(__name__)

# -------------------------------
# In-memory storage
# -------------------------------
users = {}
transactions = []
loans = {}
daily_limit = {}

# -------------------------------
# Create Account
# -------------------------------
@app.route('/create', methods=['POST'])
def create_account():
    data = request.json
    user_id = data['user_id']

    if user_id in users:
        return jsonify({"message": "User already exists"})

    users[user_id] = {
        "name": data['name'],
        "balance": 0,
        "type": data.get("type", "savings"),
        "is_active": True,
        "role": data.get("role", "user")
    }

    return jsonify({"message": "Account created"})


# -------------------------------
# Deposit
# -------------------------------
@app.route('/deposit', methods=['POST'])
def deposit():
    data = request.json
    user_id = data['user_id']
    amount = data['amount']

    if user_id not in users:
        return jsonify({"message": "User not found"})

    if not users[user_id]["is_active"]:
        return jsonify({"message": "Account locked"})

    if amount <= 0:
        return jsonify({"message": "Invalid amount"})

    users[user_id]["balance"] += amount

    transactions.append({
        "user_id": user_id,
        "type": "deposit",
        "amount": amount,
        "time": str(datetime.now())
    })

    return jsonify({"balance": users[user_id]["balance"]})


# -------------------------------
# Withdraw (with daily limit)
# -------------------------------
@app.route('/withdraw', methods=['POST'])
def withdraw():
    data = request.json
    user_id = data['user_id']
    amount = data['amount']

    if user_id not in users:
        return jsonify({"message": "User not found"})

    if not users[user_id]["is_active"]:
        return jsonify({"message": "Account locked"})

    if user_id not in daily_limit:
        daily_limit[user_id] = 0

    if daily_limit[user_id] + amount > 5000:
        return jsonify({"message": "Daily limit exceeded"})

    if users[user_id]["balance"] < amount:
        return jsonify({"message": "Insufficient balance"})

    users[user_id]["balance"] -= amount
    daily_limit[user_id] += amount

    transactions.append({
        "user_id": user_id,
        "type": "withdraw",
        "amount": amount,
        "time": str(datetime.now())
    })

    return jsonify({"balance": users[user_id]["balance"]})


# -------------------------------
# Transfer (with fee)
# -------------------------------
@app.route('/transfer', methods=['POST'])
def transfer():
    data = request.json
    sender = data['sender_id']
    receiver = data['receiver_id']
    amount = data['amount']

    fee = 10

    if sender not in users or receiver not in users:
        return jsonify({"message": "User not found"})

    if users[sender]["balance"] < amount + fee:
        return jsonify({"message": "Insufficient balance"})

    users[sender]["balance"] -= (amount + fee)
    users[receiver]["balance"] += amount

    transactions.append({
        "from": sender,
        "to": receiver,
        "type": "transfer",
        "amount": amount,
        "time": str(datetime.now())
    })

    return jsonify({"message": "Transfer successful"})


# -------------------------------
# Balance
# -------------------------------
@app.route('/balance/<user_id>', methods=['GET'])
def balance(user_id):
    if user_id not in users:
        return jsonify({"message": "User not found"})

    return jsonify(users[user_id])


# -------------------------------
# Transactions
# -------------------------------
@app.route('/transactions/<user_id>', methods=['GET'])
def get_transactions(user_id):
    user_txn = [
        t for t in transactions
        if t.get("user_id") == user_id or t.get("from") == user_id or t.get("to") == user_id
    ]
    return jsonify(user_txn)


# -------------------------------
# Mini Statement (last 5)
# -------------------------------
@app.route('/mini/<user_id>', methods=['GET'])
def mini_statement(user_id):
    user_txn = [
        t for t in transactions
        if t.get("user_id") == user_id or t.get("from") == user_id
    ]
    return jsonify(user_txn[-5:])


# -------------------------------
# Lock / Unlock
# -------------------------------
@app.route('/lock/<user_id>', methods=['POST'])
def lock(user_id):
    users[user_id]["is_active"] = False
    return jsonify({"message": "Account locked"})


@app.route('/unlock/<user_id>', methods=['POST'])
def unlock(user_id):
    users[user_id]["is_active"] = True
    return jsonify({"message": "Account unlocked"})


# -------------------------------
# Loan Apply
# -------------------------------
@app.route('/loan/apply', methods=['POST'])
def apply_loan():
    data = request.json
    user_id = data.get('user_id')
    amount = data.get('amount')

    if not user_id or not amount:
        return jsonify({"message": "Missing required fields: user_id and amount"})

    if user_id not in users:
        return jsonify({"message": "User not found"})

    loans[user_id] = {
        "amount": amount,
        "status": "pending"
    }

    return jsonify({"message": "Loan applied"})


# -------------------------------
# Loan Approve (Admin)
# -------------------------------
@app.route('/loan/approve', methods=['POST'])
def approve_loan():
    data = request.json
    admin_id = data['admin_id']
    user_id = data['user_id']

    if admin_id not in users or users[admin_id]["role"] != "admin":
        return jsonify({"message": "Access denied"})

    if user_id not in users or user_id not in loans:
        return jsonify({"message": "User or loan not found"})

    loans[user_id]["status"] = "approved"
    users[user_id]["balance"] += loans[user_id]["amount"]

    return jsonify({"message": "Loan approved"})


# -------------------------------
# EMI
# -------------------------------
@app.route('/emi', methods=['POST'])
def emi():
    data = request.json
    amount = data['amount']
    rate = data['rate']
    time = data['time']

    emi_value = (amount * rate * time) / 100
    return jsonify({"emi": emi_value})


# -------------------------------
# Total Bank Balance
# -------------------------------
@app.route('/total', methods=['GET'])
def total():
    total_balance = sum(user["balance"] for user in users.values())
    return jsonify({"total_bank_balance": total_balance})


# -------------------------------
# Run App
# -------------------------------
if __name__ == '__main__':
    app.run(debug=True)