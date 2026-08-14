"""
=========================================================
SMARTBANK AI
TRANSACTION ROUTES
=========================================================
"""

from flask import (
    Blueprint,
    render_template,
    request,
    jsonify,
    send_file
)

from datetime import datetime

import uuid
import csv
import io


# =========================================================
# 1. CREATE BLUEPRINT
# =========================================================

transaction_bp = Blueprint(
    "transactions",
    __name__,
    url_prefix="/transactions"
)


# =========================================================
# 2. SAMPLE TRANSACTIONS
# =========================================================
# Temporary data for testing.
# Later this can be replaced with MongoDB.

transactions = [

    {
        "id": "TXN10001",
        "date": "2026-08-13",
        "description": "Salary Credit",
        "type": "deposit",
        "amount": 50000,
        "status": "success"
    },

    {
        "id": "TXN10002",
        "date": "2026-08-12",
        "description": "Electricity Bill",
        "type": "withdraw",
        "amount": 2500,
        "status": "success"
    },

    {
        "id": "TXN10003",
        "date": "2026-08-11",
        "description": "Online Shopping",
        "type": "withdraw",
        "amount": 3500,
        "status": "success"
    },

    {
        "id": "TXN10004",
        "date": "2026-08-10",
        "description": "Freelance Payment",
        "type": "deposit",
        "amount": 12000,
        "status": "success"
    },

    {
        "id": "TXN10005",
        "date": "2026-08-09",
        "description": "Restaurant Payment",
        "type": "withdraw",
        "amount": 1200,
        "status": "success"
    },

    {
        "id": "TXN10006",
        "date": "2026-08-08",
        "description": "Money Transfer",
        "type": "deposit",
        "amount": 8000,
        "status": "pending"
    },

    {
        "id": "TXN10007",
        "date": "2026-08-07",
        "description": "Mobile Recharge",
        "type": "withdraw",
        "amount": 599,
        "status": "success"
    },

    {
        "id": "TXN10008",
        "date": "2026-08-06",
        "description": "Cash Deposit",
        "type": "deposit",
        "amount": 10000,
        "status": "success"
    }

]


# =========================================================
# 3. GENERATE TRANSACTION ID
# =========================================================

def generate_transaction_id():
    """Generate a unique transaction ID."""

    return "TXN-" + uuid.uuid4().hex[:8].upper()


# =========================================================
# 4. CALCULATE ACCOUNT SUMMARY
# =========================================================

def calculate_summary(transaction_list):
    """
    Calculate:

    - Total income
    - Total expenses
    - Current balance
    - Transaction count
    """

    total_income = 0
    total_expense = 0

    for transaction in transaction_list:

        if transaction.get("status") != "success":
            continue

        amount = float(
            transaction.get("amount", 0)
        )

        if transaction.get("type") == "deposit":

            total_income += amount

        elif transaction.get("type") == "withdraw":

            total_expense += amount

    current_balance = (
        total_income - total_expense
    )

    return {
        "income": total_income,
        "expense": total_expense,
        "balance": current_balance,
        "count": len(transaction_list)
    }


# =========================================================
# 5. TRANSACTIONS PAGE
# =========================================================

@transaction_bp.route("/", methods=["GET"])
def transactions_page():
    """Display transactions page."""

    summary = calculate_summary(
        transactions
    )

    return render_template(
        "transactions.html",
        transactions=transactions,
        summary=summary
    )


# =========================================================
# 6. GET ALL TRANSACTIONS
# =========================================================

@transaction_bp.route("/api", methods=["GET"])
def get_transactions():
    """Return all transactions as JSON."""

    return jsonify({
        "success": True,
        "transactions": transactions,
        "summary": calculate_summary(
            transactions
        )
    })


# =========================================================
# 7. GET ONE TRANSACTION
# =========================================================

@transaction_bp.route(
    "/api/<transaction_id>",
    methods=["GET"]
)
def get_transaction(transaction_id):
    """Return one transaction."""

    transaction = next(
        (
            item
            for item in transactions
            if item["id"] == transaction_id
        ),
        None
    )

    if transaction is None:

        return jsonify({
            "success": False,
            "message": "Transaction not found."
        }), 404

    return jsonify({
        "success": True,
        "transaction": transaction
    })


# =========================================================
# 8. ADD TRANSACTION
# =========================================================

@transaction_bp.route(
    "/api/add",
    methods=["POST"]
)
def add_transaction():
    """
    Add a new transaction.

    Expected JSON:

    {
        "description": "Salary",
        "type": "deposit",
        "amount": 50000
    }
    """

    data = request.get_json(
        silent=True
    )

    if not data:

        return jsonify({
            "success": False,
            "message": "No transaction data received."
        }), 400

    description = str(
        data.get("description", "")
    ).strip()

    transaction_type = str(
        data.get("type", "")
    ).lower()

    amount = data.get(
        "amount",
        0
    )

    # -----------------------------------------------------
    # VALIDATE DESCRIPTION
    # -----------------------------------------------------

    if not description:

        return jsonify({
            "success": False,
            "message": "Description is required."
        }), 400

    # -----------------------------------------------------
    # VALIDATE TYPE
    # -----------------------------------------------------

    if transaction_type not in [
        "deposit",
        "withdraw"
    ]:

        return jsonify({
            "success": False,
            "message": (
                "Transaction type must be "
                "deposit or withdraw."
            )
        }), 400

    # -----------------------------------------------------
    # VALIDATE AMOUNT
    # -----------------------------------------------------

    try:

        amount = float(amount)

    except (
        TypeError,
        ValueError
    ):

        return jsonify({
            "success": False,
            "message": "Amount must be a valid number."
        }), 400

    if amount <= 0:

        return jsonify({
            "success": False,
            "message": "Amount must be greater than zero."
        }), 400

    # -----------------------------------------------------
    # CREATE TRANSACTION
    # -----------------------------------------------------

    new_transaction = {

        "id": generate_transaction_id(),

        "date": datetime.now().strftime(
            "%Y-%m-%d"
        ),

        "description": description,

        "type": transaction_type,

        "amount": amount,

        "status": "success"

    }

    transactions.append(
        new_transaction
    )

    return jsonify({

        "success": True,

        "message": (
            "Transaction added successfully."
        ),

        "transaction": new_transaction

    }), 201


# =========================================================
# 9. DELETE TRANSACTION
# =========================================================

@transaction_bp.route(
    "/api/delete/<transaction_id>",
    methods=["DELETE"]
)
def delete_transaction(transaction_id):
    """Delete a transaction."""

    global transactions

    original_count = len(
        transactions
    )

    transactions = [

        transaction

        for transaction in transactions

        if transaction["id"] != transaction_id

    ]

    if len(transactions) == original_count:

        return jsonify({

            "success": False,

            "message": "Transaction not found."

        }), 404

    return jsonify({

        "success": True,

        "message": (
            "Transaction deleted successfully."
        )

    })


# =========================================================
# 10. SEARCH TRANSACTIONS
# =========================================================

@transaction_bp.route(
    "/api/search",
    methods=["GET"]
)
def search_transactions():
    """
    Search transactions.

    Example:

    /transactions/api/search?q=salary
    """

    query = request.args.get(
        "q",
        ""
    ).strip().lower()

    if not query:

        return jsonify({

            "success": True,

            "transactions": transactions,

            "count": len(transactions)

        })

    results = []

    for transaction in transactions:

        transaction_id = str(
            transaction.get("id", "")
        ).lower()

        description = str(
            transaction.get("description", "")
        ).lower()

        if (
            query in transaction_id
            or
            query in description
        ):

            results.append(
                transaction
            )

    return jsonify({

        "success": True,

        "query": query,

        "transactions": results,

        "count": len(results)

    })


# =========================================================
# 11. FILTER TRANSACTIONS
# =========================================================

@transaction_bp.route(
    "/api/filter",
    methods=["GET"]
)
def filter_transactions():
    """
    Filter transactions.

    Example:

    /transactions/api/filter?type=deposit
    """

    transaction_type = request.args.get(
        "type",
        "all"
    ).lower()

    if transaction_type == "all":

        filtered = transactions

    elif transaction_type in [
        "deposit",
        "withdraw"
    ]:

        filtered = [

            transaction

            for transaction in transactions

            if transaction.get("type")
            == transaction_type

        ]

    else:

        return jsonify({

            "success": False,

            "message": "Invalid transaction type."

        }), 400

    return jsonify({

        "success": True,

        "transactions": filtered,

        "count": len(filtered)

    })


# =========================================================
# 12. ACCOUNT SUMMARY
# =========================================================

@transaction_bp.route(
    "/api/summary",
    methods=["GET"]
)
def account_summary():
    """Return account summary."""

    summary = calculate_summary(
        transactions
    )

    return jsonify({

        "success": True,

        "summary": summary

    })


# =========================================================
# 13. EXPORT PDF
# =========================================================

@transaction_bp.route(
    "/export/pdf",
    methods=["GET"]
)
def export_pdf():
    """
    Export transactions as PDF.

    Uses:

    utils/pdf_export.py
    """

    try:

        from utils.pdf_export import (
            create_transaction_pdf
        )

        return create_transaction_pdf(
            transactions
        )

    except ImportError as error:

        return jsonify({

            "success": False,

            "message": (
                "PDF export module is not "
                "available."
            ),

            "error": str(error)

        }), 500


# =========================================================
# 14. EXPORT CSV
# =========================================================

@transaction_bp.route(
    "/export/csv",
    methods=["GET"]
)
def export_csv():
    """
    Export transactions as CSV.

    Uses:

    utils/csv_export.py
    """

    try:

        from utils.csv_export import (
            create_transaction_csv
        )

        return create_transaction_csv(
            transactions
        )

    except ImportError as error:

        return jsonify({

            "success": False,

            "message": (
                "CSV export module is not "
                "available."
            ),

            "error": str(error)

        }), 500


# =========================================================
# 15. HEALTH CHECK
# =========================================================

@transaction_bp.route(
    "/api/health",
    methods=["GET"]
)
def transaction_health():
    """
    Simple test route.

    Open:

    http://127.0.0.1:5000/transactions/api/health
    """

    return jsonify({

        "success": True,

        "message": (
            "Transactions module is working."
        )

    })


# =========================================================
# END OF FILE
# =========================================================