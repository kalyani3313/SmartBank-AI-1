"""
=========================================================
SMARTBANK AI
TRANSACTIONS ROUTES
=========================================================

This file handles:

1. Displaying transactions
2. Adding transactions
3. Searching transactions
4. Filtering transactions
5. Getting transaction details
6. Deleting transactions
7. Exporting transactions to PDF
8. Exporting transactions to CSV

The routes are designed for Flask.

MongoDB support is optional. If MongoDB is not connected,
the application can temporarily use sample transactions.
=========================================================
"""


# =========================================================
# 1. IMPORTS
# =========================================================

from flask import (
    Blueprint,
    render_template,
    request,
    jsonify,
    redirect,
    url_for
)

from datetime import datetime

import uuid


# =========================================================
# 2. CREATE BLUEPRINT
# =========================================================

transaction_bp = Blueprint(
    "transactions",
    __name__,
    url_prefix="/transactions"
)


# =========================================================
# 3. TEMPORARY TRANSACTION DATA
# =========================================================

"""
This temporary list is only for testing.

Later, this will be replaced by MongoDB.

Each transaction contains:

- id
- date
- description
- type
- amount
- status
"""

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
    }

]


# =========================================================
# 4. GENERATE TRANSACTION ID
# =========================================================

def generate_transaction_id():
    """
    Generate a unique transaction ID.
    """

    return "TXN-" + uuid.uuid4().hex[:8].upper()


# =========================================================
# 5. CALCULATE ACCOUNT SUMMARY
# =========================================================

def calculate_summary(transaction_list):
    """
    Calculate:

    - Total income
    - Total expenses
    - Current balance
    - Number of transactions
    """

    total_income = 0

    total_expense = 0


    for transaction in transaction_list:

        if transaction["status"] != "success":
            continue


        if transaction["type"] == "deposit":

            total_income += float(
                transaction["amount"]
            )


        elif transaction["type"] == "withdraw":

            total_expense += float(
                transaction["amount"]
            )


    current_balance = (
        total_income -
        total_expense
    )


    return {

        "income": total_income,

        "expense": total_expense,

        "balance": current_balance,

        "count": len(transaction_list)

    }


# =========================================================
# 6. TRANSACTIONS PAGE
# =========================================================

@transaction_bp.route("/", methods=["GET"])
def transactions_page():
    """
    Display the transactions page.
    """

    summary = calculate_summary(
        transactions
    )


    return render_template(

        "transactions.html",

        transactions=transactions,

        summary=summary

    )


# =========================================================
# 7. GET ALL TRANSACTIONS API
# =========================================================

@transaction_bp.route("/api", methods=["GET"])
def get_transactions():
    """
    Return all transactions as JSON.

    Example:

    GET /transactions/api
    """

    return jsonify({

        "success": True,

        "transactions": transactions,

        "summary": calculate_summary(
            transactions
        )

    })


# =========================================================
# 8. GET SINGLE TRANSACTION
# =========================================================

@transaction_bp.route(
    "/api/<transaction_id>",
    methods=["GET"]
)
def get_transaction(transaction_id):
    """
    Get one transaction using its ID.
    """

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
# 9. ADD NEW TRANSACTION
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

    data = request.get_json()


    if not data:

        return jsonify({

            "success": False,

            "message": "No transaction data received."

        }), 400


    description = data.get(
        "description",
        ""
    ).strip()


    transaction_type = data.get(
        "type",
        ""
    ).lower()


    amount = data.get(
        "amount",
        0
    )


    # -----------------------------------------------------
    # VALIDATION
    # -----------------------------------------------------

    if not description:

        return jsonify({

            "success": False,

            "message": "Description is required."

        }), 400


    if transaction_type not in [
        "deposit",
        "withdraw"
    ]:

        return jsonify({

            "success": False,

            "message":
                "Transaction type must be deposit or withdraw."

        }), 400


    try:

        amount = float(amount)

    except (TypeError, ValueError):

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

        "id":
            generate_transaction_id(),

        "date":
            datetime.now().strftime("%Y-%m-%d"),

        "description":
            description,

        "type":
            transaction_type,

        "amount":
            amount,

        "status":
            "success"

    }


    transactions.append(
        new_transaction
    )


    return jsonify({

        "success": True,

        "message":
            "Transaction added successfully.",

        "transaction":
            new_transaction

    }), 201


# =========================================================
# 10. DELETE TRANSACTION
# =========================================================

@transaction_bp.route(
    "/api/delete/<transaction_id>",
    methods=["DELETE"]
)
def delete_transaction(transaction_id):
    """
    Delete a transaction using its ID.
    """

    global transactions


    original_count =
        len(transactions)


    transactions = [

        transaction

        for transaction in transactions

        if transaction["id"] != transaction_id

    ]


    if len(transactions) == original_count:

        return jsonify({

            "success": False,

            "message":
                "Transaction not found."

        }), 404


    return jsonify({

        "success": True,

        "message":
            "Transaction deleted successfully."

    })


# =========================================================
# 11. SEARCH TRANSACTIONS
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

            "transactions":
                transactions

        })


    results = []


    for transaction in transactions:

        transaction_id =
            transaction["id"].lower()


        description =
            transaction["description"].lower()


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
# 12. FILTER BY TRANSACTION TYPE
# =========================================================

@transaction_bp.route(
    "/api/filter",
    methods=["GET"]
)
def filter_transactions():
    """
    Filter transactions by type.

    Example:

    /transactions/api/filter?type=deposit

    or

    /transactions/api/filter?type=withdraw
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

            if transaction["type"]
            == transaction_type

        ]


    else:

        return jsonify({

            "success": False,

            "message":
                "Invalid transaction type."

        }), 400


    return jsonify({

        "success": True,

        "transactions": filtered,

        "count": len(filtered)

    })


# =========================================================
# 13. ACCOUNT SUMMARY API
# =========================================================

@transaction_bp.route(
    "/api/summary",
    methods=["GET"]
)
def account_summary():
    """
    Return account summary.
    """

    summary = calculate_summary(
        transactions
    )


    return jsonify({

        "success": True,

        "summary": summary

    })


# =========================================================
# 14. EXPORT PDF
# =========================================================

@transaction_bp.route(
    "/export/pdf",
    methods=["GET"]
)
def export_pdf():
    """
    PDF export route.

    The actual PDF generation will be handled
    by:

    utils/pdf_export.py
    """

    try:

        from utils.pdf_export import (
            create_transaction_pdf
        )


        return create_transaction_pdf(
            transactions
        )


    except ImportError:

        return jsonify({

            "success": False,

            "message":
                "PDF export module is not configured yet."

        }), 500


# =========================================================
# 15. EXPORT CSV
# =========================================================

@transaction_bp.route(
    "/export/csv",
    methods=["GET"]
)
def export_csv():
    """
    CSV export route.

    The actual CSV generation will be handled
    by:

    utils/csv_export.py
    """

    try:

        from utils.csv_export import (
            create_transaction_csv
        )


        return create_transaction_csv(
            transactions
        )


    except ImportError:

        return jsonify({

            "success": False,

            "message":
                "CSV export module is not configured yet."

        }), 500


# =========================================================
# END OF transaction_routes.py
# =========================================================