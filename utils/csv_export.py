"""
=========================================================
SMARTBANK AI
TRANSACTION CSV EXPORT
=========================================================

This file generates a CSV file containing the user's
transaction history.

Used by:

backend/transactions/transaction_routes.py
=========================================================
"""


# =========================================================
# 1. IMPORTS
# =========================================================

import csv

from io import StringIO

from flask import Response

from datetime import datetime


# =========================================================
# 2. CREATE TRANSACTION CSV
# =========================================================

def create_transaction_csv(transactions):
    """
    Generate a CSV file containing all transactions.

    Parameters:
        transactions (list):
            List of transaction dictionaries.

    Returns:
        Flask Response containing the CSV file.
    """


    # -----------------------------------------------------
    # CREATE CSV IN MEMORY
    # -----------------------------------------------------

    output = StringIO()


    writer = csv.writer(
        output
    )


    # -----------------------------------------------------
    # CSV TITLE
    # -----------------------------------------------------

    writer.writerow([
        "SmartBank AI"
    ])


    writer.writerow([
        "Transaction History"
    ])


    writer.writerow([
        "Generated",
        datetime.now().strftime(
            "%d %B %Y, %I:%M %p"
        )
    ])


    # Empty row

    writer.writerow([])


    # -----------------------------------------------------
    # TABLE HEADER
    # -----------------------------------------------------

    writer.writerow([

        "Transaction ID",

        "Date",

        "Description",

        "Type",

        "Amount",

        "Status"

    ])


    # -----------------------------------------------------
    # ADD TRANSACTIONS
    # -----------------------------------------------------

    for transaction in transactions:

        writer.writerow([

            transaction.get(
                "id",
                "-"
            ),

            transaction.get(
                "date",
                "-"
            ),

            transaction.get(
                "description",
                "-"
            ),

            transaction.get(
                "type",
                "-"
            ).capitalize(),

            transaction.get(
                "amount",
                0
            ),

            transaction.get(
                "status",
                "-"
            ).capitalize()

        ])


    # -----------------------------------------------------
    # HANDLE EMPTY TRANSACTION LIST
    # -----------------------------------------------------

    if not transactions:

        writer.writerow([

            "-",

            "-",

            "No transactions found",

            "-",

            "0",

            "-"

        ])


    # -----------------------------------------------------
    # GET CSV CONTENT
    # -----------------------------------------------------

    csv_data = output.getvalue()


    output.close()


    # -----------------------------------------------------
    # CREATE FLASK RESPONSE
    # -----------------------------------------------------

    response = Response(

        csv_data,

        mimetype="text/csv"

    )


    # -----------------------------------------------------
    # DOWNLOAD FILE NAME
    # -----------------------------------------------------

    response.headers[
        "Content-Disposition"
    ] = (

        "attachment; "
        "filename=smartbank_transactions.csv"

    )


    # -----------------------------------------------------
    # RETURN RESPONSE
    # -----------------------------------------------------

    return response


# =========================================================
# END OF csv_export.py
# =========================================================