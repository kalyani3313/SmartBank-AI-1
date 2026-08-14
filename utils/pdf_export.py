"""
=========================================================
SMARTBANK AI
TRANSACTION PDF EXPORT
=========================================================

This file generates a professional PDF containing
the user's transaction history.

Used by:

backend/transactions/transaction_routes.py
=========================================================
"""


# =========================================================
# 1. IMPORTS
# =========================================================

from io import BytesIO

from flask import send_file

from reportlab.lib import colors

from reportlab.lib.pagesizes import A4, landscape

from reportlab.lib.styles import getSampleStyleSheet

from reportlab.lib.enums import TA_CENTER

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from reportlab.lib.units import mm

from datetime import datetime


# =========================================================
# 2. CURRENCY FORMATTER
# =========================================================

def format_currency(amount):
    """
    Format amount as Indian Rupees.
    """

    try:

        amount = float(amount)

    except (TypeError, ValueError):

        amount = 0

    return f"₹{amount:,.2f}"


# =========================================================
# 3. CALCULATE SUMMARY
# =========================================================

def calculate_summary(transactions):
    """
    Calculate:

    - Total income
    - Total expense
    - Current balance
    - Transaction count
    """

    total_income = 0

    total_expense = 0


    for transaction in transactions:

        if transaction.get("status") != "success":

            continue


        transaction_type = (
            transaction.get("type", "")
            .lower()
        )


        amount = float(
            transaction.get("amount", 0)
        )


        if transaction_type == "deposit":

            total_income += amount


        elif transaction_type == "withdraw":

            total_expense += amount


    balance = (
        total_income -
        total_expense
    )


    return {

        "income": total_income,

        "expense": total_expense,

        "balance": balance,

        "count": len(transactions)

    }


# =========================================================
# 4. CREATE TRANSACTION PDF
# =========================================================

def create_transaction_pdf(transactions):
    """
    Generate a PDF containing all transactions.

    Parameters:
        transactions (list):
            List of transaction dictionaries.

    Returns:
        Flask send_file response.
    """


    # -----------------------------------------------------
    # CREATE PDF IN MEMORY
    # -----------------------------------------------------

    pdf_buffer = BytesIO()


    document = SimpleDocTemplate(

        pdf_buffer,

        pagesize=landscape(A4),

        rightMargin=15 * mm,

        leftMargin=15 * mm,

        topMargin=15 * mm,

        bottomMargin=15 * mm

    )


    # -----------------------------------------------------
    # STYLES
    # -----------------------------------------------------

    styles = getSampleStyleSheet()


    title_style = styles["Title"]

    title_style.alignment = TA_CENTER

    title_style.fontSize = 22

    title_style.leading = 28


    subtitle_style = styles["Normal"]

    subtitle_style.alignment = TA_CENTER

    subtitle_style.fontSize = 10


    normal_style = styles["Normal"]

    normal_style.fontSize = 9


    # -----------------------------------------------------
    # STORY
    # -----------------------------------------------------

    story = []


    # -----------------------------------------------------
    # TITLE
    # -----------------------------------------------------

    story.append(

        Paragraph(
            "SmartBank AI",
            title_style
        )

    )


    story.append(

        Paragraph(
            "Transaction History",
            subtitle_style
        )

    )


    story.append(
        Spacer(1, 8 * mm)
    )


    # -----------------------------------------------------
    # GENERATED DATE
    # -----------------------------------------------------

    generated_date = datetime.now().strftime(
        "%d %B %Y, %I:%M %p"
    )


    story.append(

        Paragraph(

            f"<b>Generated:</b> {generated_date}",

            normal_style

        )

    )


    story.append(
        Spacer(1, 5 * mm)
    )


    # -----------------------------------------------------
    # ACCOUNT SUMMARY
    # -----------------------------------------------------

    summary = calculate_summary(
        transactions
    )


    summary_data = [

        [
            "Current Balance",
            "Total Income",
            "Total Expense",
            "Transactions"
        ],

        [
            format_currency(
                summary["balance"]
            ),

            format_currency(
                summary["income"]
            ),

            format_currency(
                summary["expense"]
            ),

            str(summary["count"])

        ]

    ]


    summary_table = Table(

        summary_data,

        colWidths=[
            60 * mm,
            60 * mm,
            60 * mm,
            45 * mm
        ]

    )


    summary_table.setStyle(

        TableStyle([

            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#2563eb")
            ),

            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),

            (
                "BACKGROUND",
                (0, 1),
                (-1, 1),
                colors.HexColor("#f8fafc")
            ),

            (
                "TEXTCOLOR",
                (0, 1),
                (-1, 1),
                colors.HexColor("#0f172a")
            ),

            (
                "FONTNAME",
                (0, 0),
                (-1, 0),
                "Helvetica-Bold"
            ),

            (
                "FONTNAME",
                (0, 1),
                (-1, 1),
                "Helvetica-Bold"
            ),

            (
                "ALIGN",
                (0, 0),
                (-1, -1),
                "CENTER"
            ),

            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "MIDDLE"
            ),

            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.HexColor("#e2e8f0")
            ),

            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                8
            ),

            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                8
            )

        ])

    )


    story.append(summary_table)


    story.append(
        Spacer(1, 8 * mm)
    )


    # -----------------------------------------------------
    # TRANSACTION TABLE HEADER
    # -----------------------------------------------------

    table_data = [

        [
            "Transaction ID",
            "Date",
            "Description",
            "Type",
            "Amount",
            "Status"
        ]

    ]


    # -----------------------------------------------------
    # ADD TRANSACTIONS
    # -----------------------------------------------------

    for transaction in transactions:

        transaction_id = (
            transaction.get("id", "-")
        )


        transaction_date = (
            transaction.get("date", "-")
        )


        description = (
            transaction.get(
                "description",
                "-"
            )
        )


        transaction_type = (
            transaction.get(
                "type",
                "-"
            )
        )


        amount = format_currency(

            transaction.get(
                "amount",
                0
            )

        )


        status = (
            transaction.get(
                "status",
                "-"
            )
        )


        transaction_type = (
            transaction_type
            .capitalize()
        )


        status = (
            status
            .capitalize()
        )


        table_data.append(

            [

                transaction_id,

                transaction_date,

                description,

                transaction_type,

                amount,

                status

            ]

        )


    # -----------------------------------------------------
    # EMPTY TRANSACTION MESSAGE
    # -----------------------------------------------------

    if len(table_data) == 1:

        table_data.append(

            [
                "-",
                "-",
                "No transactions found",
                "-",
                "-",
                "-"
            ]

        )


    # -----------------------------------------------------
    # CREATE TRANSACTION TABLE
    # -----------------------------------------------------

    transaction_table = Table(

        table_data,

        colWidths=[
            35 * mm,
            30 * mm,
            70 * mm,
            30 * mm,
            35 * mm,
            30 * mm
        ],

        repeatRows=1

    )


    # -----------------------------------------------------
    # TABLE STYLE
    # -----------------------------------------------------

    transaction_table.setStyle(

        TableStyle([

            # Header

            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#0f172a")
            ),

            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),

            (
                "FONTNAME",
                (0, 0),
                (-1, 0),
                "Helvetica-Bold"
            ),

            (
                "FONTSIZE",
                (0, 0),
                (-1, -1),
                8
            ),

            # Body

            (
                "TEXTCOLOR",
                (0, 1),
                (-1, -1),
                colors.HexColor("#475569")
            ),

            (
                "BACKGROUND",
                (0, 1),
                (-1, -1),
                colors.white
            ),

            # Grid

            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.4,
                colors.HexColor("#cbd5e1")
            ),

            # Alignment

            (
                "ALIGN",
                (0, 0),
                (-1, -1),
                "CENTER"
            ),

            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "MIDDLE"
            ),

            # Padding

            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                7
            ),

            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                7
            )

        ])

    )


    # -----------------------------------------------------
    # COLOR DEPOSIT / WITHDRAWAL
    # -----------------------------------------------------

    for row_number, transaction in enumerate(
        transactions,
        start=1
    ):

        transaction_type = (
            transaction.get(
                "type",
                ""
            ).lower()
        )


        if transaction_type == "deposit":

            transaction_table.setStyle(

                TableStyle([

                    (
                        "TEXTCOLOR",
                        (4, row_number),
                        (4, row_number),
                        colors.HexColor("#15803d")
                    )

                ])

            )


        elif transaction_type == "withdraw":

            transaction_table.setStyle(

                TableStyle([

                    (
                        "TEXTCOLOR",
                        (4, row_number),
                        (4, row_number),
                        colors.HexColor("#dc2626")
                    )

                ])

            )


    story.append(
        transaction_table
    )


    story.append(
        Spacer(1, 8 * mm)
    )


    # -----------------------------------------------------
    # FOOTER
    # -----------------------------------------------------

    story.append(

        Paragraph(

            "SmartBank AI • Secure Personal Banking Dashboard",

            subtitle_style

        )

    )


    # -----------------------------------------------------
    # BUILD PDF
    # -----------------------------------------------------

    document.build(story)


    # -----------------------------------------------------
    # PREPARE FILE
    # -----------------------------------------------------

    pdf_buffer.seek(0)


    filename = (
        "smartbank_transaction_history.pdf"
    )


    return send_file(

        pdf_buffer,

        mimetype="application/pdf",

        as_attachment=True,

        download_name=filename

    )


# =========================================================
# END OF pdf_export.py
# =========================================================