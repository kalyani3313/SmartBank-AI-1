/* =========================================================
   SMARTBANK AI
   TRANSACTIONS PAGE
   transactions.js
   ========================================================= */


/* =========================================================
   1. SAMPLE TRANSACTION DATA
   ========================================================= */

/*
   These are temporary transactions for testing the UI.

   Later, Member 5 will connect this page
   with Flask + MongoDB.
*/

let transactions = [

    {
        id: "TXN10001",
        date: "2026-08-13",
        description: "Salary Credit",
        type: "deposit",
        amount: 50000,
        status: "success"
    },

    {
        id: "TXN10002",
        date: "2026-08-12",
        description: "Electricity Bill",
        type: "withdraw",
        amount: 2500,
        status: "success"
    },

    {
        id: "TXN10003",
        date: "2026-08-11",
        description: "Online Shopping",
        type: "withdraw",
        amount: 3500,
        status: "success"
    },

    {
        id: "TXN10004",
        date: "2026-08-10",
        description: "Freelance Payment",
        type: "deposit",
        amount: 12000,
        status: "success"
    },

    {
        id: "TXN10005",
        date: "2026-08-09",
        description: "Restaurant Payment",
        type: "withdraw",
        amount: 1200,
        status: "success"
    },

    {
        id: "TXN10006",
        date: "2026-08-08",
        description: "Money Transfer",
        type: "deposit",
        amount: 8000,
        status: "pending"
    },

    {
        id: "TXN10007",
        date: "2026-08-07",
        description: "Mobile Recharge",
        type: "withdraw",
        amount: 599,
        status: "success"
    },

    {
        id: "TXN10008",
        date: "2026-08-06",
        description: "Cash Deposit",
        type: "deposit",
        amount: 10000,
        status: "success"
    }

];


/* =========================================================
   2. GLOBAL VARIABLES
   ========================================================= */

let filteredTransactions = [...transactions];

let currentPage = 1;

const transactionsPerPage = 5;


/* =========================================================
   3. DOM ELEMENTS
   ========================================================= */

const tableBody =
    document.getElementById("transactionTableBody");

const searchInput =
    document.getElementById("searchInput");

const typeFilter =
    document.getElementById("typeFilter");

const dateFilter =
    document.getElementById("dateFilter");

const refreshBtn =
    document.getElementById("refreshBtn");

const exportPdfBtn =
    document.getElementById("exportPdfBtn");

const exportCsvBtn =
    document.getElementById("exportCsvBtn");

const currentBalance =
    document.getElementById("currentBalance");

const totalIncome =
    document.getElementById("totalIncome");

const totalExpense =
    document.getElementById("totalExpense");

const transactionCount =
    document.getElementById("transactionCount");

const previousBtn =
    document.getElementById("previousBtn");

const nextBtn =
    document.getElementById("nextBtn");

const pageNumber =
    document.getElementById("pageNumber");


/* =========================================================
   4. MODAL ELEMENTS
   ========================================================= */

const transactionModal =
    document.getElementById("transactionModal");

const modalCloseBtn =
    document.getElementById("modalCloseBtn");

const modalDoneBtn =
    document.getElementById("modalDoneBtn");

const modalTransactionId =
    document.getElementById("modalTransactionId");

const modalDate =
    document.getElementById("modalDate");

const modalDescription =
    document.getElementById("modalDescription");

const modalType =
    document.getElementById("modalType");

const modalAmount =
    document.getElementById("modalAmount");

const modalStatus =
    document.getElementById("modalStatus");


/* =========================================================
   5. NOTIFICATION ELEMENTS
   ========================================================= */

const notificationBtn =
    document.getElementById("notificationBtn");

const notificationPanel =
    document.getElementById("notificationPanel");

const closeNotificationBtn =
    document.getElementById("closeNotificationBtn");


/* =========================================================
   6. SIDEBAR ELEMENTS
   ========================================================= */

const menuBtn =
    document.getElementById("menuBtn");

const sidebar =
    document.querySelector(".sidebar");


/* =========================================================
   7. FORMAT CURRENCY
   ========================================================= */

function formatCurrency(amount) {

    return new Intl.NumberFormat("en-IN", {

        style: "currency",

        currency: "INR",

        maximumFractionDigits: 2

    }).format(amount);

}


/* =========================================================
   8. FORMAT DATE
   ========================================================= */

function formatDate(dateString) {

    const date = new Date(dateString);

    return date.toLocaleDateString("en-IN", {

        day: "2-digit",

        month: "short",

        year: "numeric"

    });

}


/* =========================================================
   9. GENERATE TRANSACTION ID
   ========================================================= */

function generateTransactionId() {

    const randomNumber =
        Math.floor(10000 + Math.random() * 90000);

    return `TXN${randomNumber}`;

}


/* =========================================================
   10. CALCULATE ACCOUNT SUMMARY
   ========================================================= */

function calculateSummary() {

    let income = 0;

    let expense = 0;


    transactions.forEach(transaction => {

        if (transaction.status === "success") {

            if (transaction.type === "deposit") {

                income += transaction.amount;

            }

            else if (transaction.type === "withdraw") {

                expense += transaction.amount;

            }

        }

    });


    const balance = income - expense;


    totalIncome.textContent =
        formatCurrency(income);

    totalExpense.textContent =
        formatCurrency(expense);

    currentBalance.textContent =
        formatCurrency(balance);

    transactionCount.textContent =
        transactions.length;

}


/* =========================================================
   11. RENDER TRANSACTIONS
   ========================================================= */

function renderTransactions() {

    tableBody.innerHTML = "";


    if (filteredTransactions.length === 0) {

        tableBody.innerHTML = `

            <tr class="empty-row">

                <td colspan="7">

                    <div class="empty-state">

                        <i class="fa-solid fa-receipt"></i>

                        <h3>
                            No Transactions Found
                        </h3>

                        <p>
                            Try changing your search or filters.
                        </p>

                    </div>

                </td>

            </tr>

        `;

        updatePagination();

        return;

    }


    const startIndex =
        (currentPage - 1) * transactionsPerPage;


    const endIndex =
        startIndex + transactionsPerPage;


    const pageTransactions =
        filteredTransactions.slice(
            startIndex,
            endIndex
        );


    pageTransactions.forEach(transaction => {

        const row =
            document.createElement("tr");


        const typeIcon =
            transaction.type === "deposit"

                ? "fa-arrow-down"

                : "fa-arrow-up";


        const typeText =
            transaction.type === "deposit"

                ? "Deposit"

                : "Withdrawal";


        const amountClass =
            transaction.type === "deposit"

                ? "income"

                : "expense";


        const amountPrefix =
            transaction.type === "deposit"

                ? "+"

                : "-";


        const statusClass =
            transaction.status;


        const statusText =
            transaction.status.charAt(0).toUpperCase()
            +
            transaction.status.slice(1);


        row.innerHTML = `

            <td>

                <span class="transaction-id">

                    ${transaction.id}

                </span>

            </td>


            <td>

                ${formatDate(transaction.date)}

            </td>


            <td>

                ${transaction.description}

            </td>


            <td>

                <span class="transaction-type ${transaction.type}">

                    <i class="fa-solid ${typeIcon}"></i>

                    ${typeText}

                </span>

            </td>


            <td>

                <span class="amount ${amountClass}">

                    ${amountPrefix}
                    ${formatCurrency(transaction.amount)}

                </span>

            </td>


            <td>

                <span class="status ${statusClass}">

                    ${statusText}

                </span>

            </td>


            <td>

                <button

                    class="view-btn"

                    title="View transaction"

                    onclick="showTransactionDetails('${transaction.id}')">

                    <i class="fa-solid fa-eye"></i>

                </button>

            </td>

        `;


        tableBody.appendChild(row);

    });


    updatePagination();

}


/* =========================================================
   12. SEARCH TRANSACTIONS
   ========================================================= */

function searchTransactions() {

    const searchTerm =
        searchInput.value
            .toLowerCase()
            .trim();


    const selectedType =
        typeFilter.value;


    const selectedDate =
        dateFilter.value;


    filteredTransactions =
        transactions.filter(transaction => {


            /* Search */

            const matchesSearch =

                transaction.id
                    .toLowerCase()
                    .includes(searchTerm)

                ||

                transaction.description
                    .toLowerCase()
                    .includes(searchTerm);


            /* Type */

            const matchesType =

                selectedType === "all"

                ||

                transaction.type === selectedType;


            /* Date */

            const matchesDate =
                checkDateFilter(
                    transaction.date,
                    selectedDate
                );


            return (

                matchesSearch

                &&

                matchesType

                &&

                matchesDate

            );

        });


    currentPage = 1;

    renderTransactions();

}


/* =========================================================
   13. DATE FILTER
   ========================================================= */

function checkDateFilter(
    transactionDate,
    selectedDate
) {

    if (selectedDate === "all") {

        return true;

    }


    const date =
        new Date(transactionDate);


    const today =
        new Date();


    today.setHours(0, 0, 0, 0);


    date.setHours(0, 0, 0, 0);


    const difference =
        today - date;


    const days =
        difference / (
            1000 *
            60 *
            60 *
            24
        );


    if (selectedDate === "today") {

        return days === 0;

    }


    if (selectedDate === "week") {

        return days >= 0 && days <= 7;

    }


    if (selectedDate === "month") {

        return (

            date.getMonth() === today.getMonth()

            &&

            date.getFullYear() === today.getFullYear()

        );

    }


    return true;

}


/* =========================================================
   14. PAGINATION
   ========================================================= */

function updatePagination() {

    const totalPages =
        Math.ceil(
            filteredTransactions.length /
            transactionsPerPage
        );


    pageNumber.textContent =
        `Page ${currentPage} of ${Math.max(totalPages, 1)}`;


    previousBtn.disabled =
        currentPage <= 1;


    nextBtn.disabled =
        currentPage >= totalPages
        ||
        totalPages === 0;

}


/* =========================================================
   15. NEXT PAGE
   ========================================================= */

function goToNextPage() {

    const totalPages =
        Math.ceil(
            filteredTransactions.length /
            transactionsPerPage
        );


    if (currentPage < totalPages) {

        currentPage++;

        renderTransactions();

        window.scrollTo({

            top: 0,

            behavior: "smooth"

        });

    }

}


/* =========================================================
   16. PREVIOUS PAGE
   ========================================================= */

function goToPreviousPage() {

    if (currentPage > 1) {

        currentPage--;

        renderTransactions();

        window.scrollTo({

            top: 0,

            behavior: "smooth"

        });

    }

}


/* =========================================================
   17. SHOW TRANSACTION DETAILS
   ========================================================= */

function showTransactionDetails(transactionId) {

    const transaction =
        transactions.find(
            item => item.id === transactionId
        );


    if (!transaction) {

        return;

    }


    modalTransactionId.textContent =
        transaction.id;


    modalDate.textContent =
        formatDate(transaction.date);


    modalDescription.textContent =
        transaction.description;


    modalType.textContent =
        transaction.type === "deposit"

            ? "Deposit"

            : "Withdrawal";


    const prefix =
        transaction.type === "deposit"

            ? "+"

            : "-";


    modalAmount.textContent =
        prefix +
        formatCurrency(transaction.amount);


    modalStatus.textContent =
        transaction.status
            .charAt(0)
            .toUpperCase()
        +
        transaction.status.slice(1);


    transactionModal.classList.add("show");


    document.body.style.overflow =
        "hidden";

}


/* =========================================================
   18. CLOSE TRANSACTION MODAL
   ========================================================= */

function closeTransactionModal() {

    transactionModal.classList.remove("show");

    document.body.style.overflow =
        "";

}


/* =========================================================
   19. REFRESH TRANSACTIONS
   ========================================================= */

function refreshTransactions() {

    refreshBtn.classList.add("loading");


    const icon =
        refreshBtn.querySelector("i");


    icon.style.animation =
        "spin 0.8s linear infinite";


    setTimeout(() => {

        filteredTransactions =
            [...transactions];


        searchInput.value =
            "";


        typeFilter.value =
            "all";


        dateFilter.value =
            "all";


        currentPage = 1;


        calculateSummary();

        renderTransactions();


        icon.style.animation =
            "";


        refreshBtn.classList.remove("loading");


    }, 700);

}


/* =========================================================
   20. EXPORT CSV
   ========================================================= */

function exportCSV() {

    if (filteredTransactions.length === 0) {

        alert(
            "There are no transactions to export."
        );

        return;

    }


    let csvContent = "";


    csvContent +=
        "Transaction ID,Date,Description,Type,Amount,Status\n";


    filteredTransactions.forEach(transaction => {

        const row = [

            transaction.id,

            transaction.date,

            `"${transaction.description}"`,

            transaction.type,

            transaction.amount,

            transaction.status

        ];


        csvContent +=
            row.join(",") + "\n";

    });


    const blob =
        new Blob(
            [csvContent],
            {
                type: "text/csv;charset=utf-8;"
            }
        );


    const url =
        URL.createObjectURL(blob);


    const link =
        document.createElement("a");


    link.href = url;


    link.download =
        "smartbank-transactions.csv";


    document.body.appendChild(link);


    link.click();


    document.body.removeChild(link);


    URL.revokeObjectURL(url);

}


/* =========================================================
   21. EXPORT PDF
   ========================================================= */

/*
   The actual professional PDF generation
   will later be handled by Flask using:

   utils/pdf_export.py

   For now this button sends a request
   to the backend endpoint.
*/

function exportPDF() {

    if (filteredTransactions.length === 0) {

        alert(
            "There are no transactions to export."
        );

        return;

    }


    window.location.href =
        "/transactions/export/pdf";

}


/* =========================================================
   22. NOTIFICATION PANEL
   ========================================================= */

function toggleNotificationPanel() {

    notificationPanel.classList.toggle("show");

}


/* =========================================================
   23. CLOSE NOTIFICATION PANEL
   ========================================================= */

function closeNotificationPanel() {

    notificationPanel.classList.remove("show");

}


/* =========================================================
   24. MOBILE SIDEBAR
   ========================================================= */

function toggleSidebar() {

    sidebar.classList.toggle("open");

}


/* =========================================================
   25. CLOSE SIDEBAR WHEN LINK IS CLICKED
   ========================================================= */

function closeSidebarOnNavigation() {

    const navLinks =
        document.querySelectorAll(
            ".sidebar .nav-item"
        );


    navLinks.forEach(link => {

        link.addEventListener(
            "click",
            () => {

                sidebar.classList.remove("open");

            }
        );

    });

}


/* =========================================================
   26. CLOSE MODAL WHEN CLICKING OUTSIDE
   ========================================================= */

function handleModalOutsideClick(event) {

    if (event.target === transactionModal) {

        closeTransactionModal();

    }

}


/* =========================================================
   27. KEYBOARD CONTROLS
   ========================================================= */

function handleKeyboardControls(event) {

    if (event.key === "Escape") {

        closeTransactionModal();

        closeNotificationPanel();

    }

}


/* =========================================================
   28. EVENT LISTENERS
   ========================================================= */


/* Search */

if (searchInput) {

    searchInput.addEventListener(
        "input",
        searchTransactions
    );

}


/* Type filter */

if (typeFilter) {

    typeFilter.addEventListener(
        "change",
        searchTransactions
    );

}


/* Date filter */

if (dateFilter) {

    dateFilter.addEventListener(
        "change",
        searchTransactions
    );

}


/* Refresh */

if (refreshBtn) {

    refreshBtn.addEventListener(
        "click",
        refreshTransactions
    );

}


/* CSV */

if (exportCsvBtn) {

    exportCsvBtn.addEventListener(
        "click",
        exportCSV
    );

}


/* PDF */

if (exportPdfBtn) {

    exportPdfBtn.addEventListener(
        "click",
        exportPDF
    );

}


/* Previous */

if (previousBtn) {

    previousBtn.addEventListener(
        "click",
        goToPreviousPage
    );

}


/* Next */

if (nextBtn) {

    nextBtn.addEventListener(
        "click",
        goToNextPage
    );

}


/* Close modal */

if (modalCloseBtn) {

    modalCloseBtn.addEventListener(
        "click",
        closeTransactionModal
    );

}


if (modalDoneBtn) {

    modalDoneBtn.addEventListener(
        "click",
        closeTransactionModal
    );

}


/* Modal outside click */

if (transactionModal) {

    transactionModal.addEventListener(
        "click",
        handleModalOutsideClick
    );

}


/* Notification */

if (notificationBtn) {

    notificationBtn.addEventListener(
        "click",
        toggleNotificationPanel
    );

}


if (closeNotificationBtn) {

    closeNotificationBtn.addEventListener(
        "click",
        closeNotificationPanel
    );

}


/* Mobile menu */

if (menuBtn) {

    menuBtn.addEventListener(
        "click",
        toggleSidebar
    );

}


/* Keyboard */

document.addEventListener(
    "keydown",
    handleKeyboardControls
);


/* Close sidebar after navigation */

closeSidebarOnNavigation();


/* =========================================================
   29. ADD SPIN ANIMATION
   ========================================================= */

const style =
    document.createElement("style");


style.textContent = `

    @keyframes spin {

        from {
            transform: rotate(0deg);
        }

        to {
            transform: rotate(360deg);
        }

    }

`;


document.head.appendChild(style);


/* =========================================================
   30. INITIALIZE PAGE
   ========================================================= */

function initializeTransactionsPage() {

    calculateSummary();

    renderTransactions();

}


/* Start */

document.addEventListener(
    "DOMContentLoaded",
    initializeTransactionsPage
);


/* =========================================================
   END OF transactions.js
   ========================================================= */