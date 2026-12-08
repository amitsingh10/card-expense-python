<<<<<<< HEAD
# Expense Tracker Web Application

A full-stack, private expense and balance tracking web application with interactive weekly and monthly dashboards, opening and closing balance calculation, category filtering, and SQLite database persistence.

---

## 🌟 Implemented Requirements

| Requirement | Implementation Detail |
| :--- | :--- |
| **List of Expenses** | View all expenses and credits with date, category pill, type badge, description, and currency amount. |
| **Opening & Closing Balance** | Dynamically computed for any period (Weekly, Monthly, Last Month, All-Time, or Custom Date Range): <br>$$\text{Closing Balance} = \text{Opening Balance} + \text{Period Credits} - \text{Period Expenses}$$ |
| **Expense Category** | Pre-seeded with 9 standard expense categories (Groceries, Dining, Housing, Utilities, Transportation, etc.) and 5 credit categories (Salary, Freelance, Investments, etc.). Supports custom categories. |
| **Date of Expense** | Explicit date picker for recording the exact date of every expense/credit (defaults to today). |
| **Authentication** | Secure password hashing (`scrypt`/`pbkdf2` via `werkzeug.security`) and HTTP-Only session cookies. Complete user isolation: users only see and manage their own data. |
| **Small Entry Form** | Intuitive quick-entry form with Type toggle (`Expense` vs `Credit`), Amount ($), Category selector, Date picker, and Description. |
| **Weekly / Monthly Dashboard** | One-click period switcher for **This Month**, **This Week**, **Last Month**, **All-Time**, or **Custom Range**, with automatic date boundary recalculation. |
| **Category & Type Filters** | Filter transactions by Type (`All`, `Expense`, `Credit`), by Category dropdown, or by live text search. |
| **Totals for Expenses & Credits** | Prominent real-time summary cards: **Opening Balance**, **Total Credits**, **Total Expenses**, and **Closing Balance** (with net period change indicator). |
| **Visual Analytics** | Chart.js doughnut chart for category spending distribution and dual-bar timeline chart for income vs. expenses over time. |
| **Database Persistence** | Built on SQLite with relational foreign keys (`users`, `categories`, `transactions`). All records persist and reload automatically on login. |

---

## 🏗️ Architecture & Technologies

- **Backend**: Python 3 (Flask 3.1) REST API with session auth, SQLite database connection pooling, and parameterization to guard against SQL injection.
- **Frontend**: Responsive Single-Page Application (SPA) styled with **Tailwind CSS**, dynamic **Lucide icons**, and **Chart.js** data visualizations.
- **Database**: SQLite3 (`expenses.db`) with automatic schema initialization and relational foreign keys.
- **Testing**: **Pytest** test suite verifying authentication, categories, transactions, validation rules, and balance calculations across periods.

---

## 🚀 Quickstart Guide

### 1. Prerequisites
Ensure Python is installed on your computer.

### 2. Run the Application
You can run the application with one click using `run.bat` or via terminal:

```powershell
python app.py
```
*(Or if using Anaconda directly)*:
```powershell
& "C:\Users\HP\anaconda3\python.exe" app.py
```

Open your browser at:
👉 **`http://127.0.0.1:5000`**

---

## 👤 Instant Exploration & Accounts

Pre-populated accounts are already seeded in the database:

### 1. Standard User
- **Email**: `demo@expensetracker.com`
- **Password**: `password123`
- Pre-populated with realistic INR expenses, credits, and baseline balance.

### 2. Administrator Account (Admin Panel)
- **Email**: `admin@expensetracker.com`
- **Password**: `admin123456`
- Has access to the **Admin Dashboard** in the navbar to view platform-wide metrics, manage user accounts, toggle admin privileges, and inspect total volume.

---

## 🎨 Theme & Appearance Customization

The application features full runtime theme switching:
- **Light / Dark Mode**: Toggle with the sun/moon button in the top navbar.
- **Color Accent Palettes**: Click the palette icon in the navbar to choose between **Indigo**, **Emerald**, **Ocean**, **Rose**, **Amber**, or **Purple**.
- All preferences persist in your browser via `localStorage`.

You can also click the **"Fill demo credentials"** button directly on the login screen to sign in with one click.

Alternatively, switch to the **"Create Account"** tab to register a new private account with your own custom starting balance.

---

## 🧪 Running the Test Suite

Run all unit and integration tests with `pytest`:

```powershell
& "C:\Users\HP\anaconda3\python.exe" -m pytest -v tests
```

### Test Coverage Highlights:
- `test_auth.py`: Email formatting validation, password length checks, duplicate email rejection, password hashing, and user credential verification.
- `test_transactions.py`: Transaction creation, category association, negative/zero amount rejection, empty description rejection, category type matching, search & type filtering, and deletion.
- `test_balances.py`: Weekly and monthly date range derivations, multi-period opening and closing balance calculation, prior transaction impacts, and cumulative all-time summaries.
- `test_cards.py`: Card field validation (strict 4-digit masking, bounds checking), remaining credit calculation (`credit_limit - outstanding`), statement cycles and bill analysis totals (billed, minimum due, full due, due date), cash advance execution with configurable fee calculation, fee comment verification (`"Cash advance fee – transfer from [Issuer] ending [last_four] to [destination]"`), and credit exhaustion guards.
- `test_admin_theme.py`: Public theme loading, Admin persistent database storage in `app_settings`, role-based access control (403 for non-admins), and live app-wide CSS variable updates.
- `test_api.py`: Full API workflow covering authentication, categories, transaction management, filtering, and summary calculations.

---

## 💳 Credit Card Management & Cash Advance Features

1. **Credit Card Portfolio**:
   - Add credit cards with Card Name/Label, Issuer, Last 4 digits (never stores full card number), Credit Limit, Statement Closing Day (1–31), Payment Due Day (1–31), and configurable Cash Advance Fee Rate.
   - **Remaining Available Credit**: Real-time display of available credit computed as `credit_limit - outstanding_balance`, updating dynamically as expenses or cash advances occur.

2. **Bill Analysis & Spending Details**:
   - Covers current and past statement cycles with total billed, total spent, payments made, minimum amount due, full amount due, and due date.
   - Category spending breakdown and full transaction history per credit card.

3. **Cash Advance with Extra Charge**:
   - Withdraw/transfer funds from a credit card to an account.
   - Automatically computes and applies the extra charge (configurable fee % with minimum fee threshold).
   - Records both the withdrawal and the extra charge as expenses in the expense list.
   - Accurately generates the required comment:
     `"Cash advance fee – transfer from [Issuer] ending [last_four] to [destination account]"` (e.g., `Cash advance fee – transfer from Visa ending 1234 to Savings account`).

4. **Admin-Controlled App-Wide Theme & Colors**:
   - Administrators can configure the primary theme color, font color, default mode, and cash advance fee parameters directly from the Admin Panel.
   - Stored persistently in the database (`app_settings` table) and loaded on startup for every user via native CSS variables (`--accent-primary`, `--app-text`).

---

## 📊 Balance Calculation Details

1. **Baseline Balance**: Each user has an initial starting balance (set at registration or adjusted anytime via the profile badge).
2. **Opening Balance for a Period $[D_{start}, D_{end}]$**:
   $$\text{Opening Balance} = \text{Baseline Balance} + \sum_{t < D_{start}} \text{Credits} - \sum_{t < D_{start}} \text{Expenses}$$
3. **Period Totals**:
   $$\text{Period Credits} = \sum_{D_{start} \le t \le D_{end}} \text{Credits}, \quad \text{Period Expenses} = \sum_{D_{start} \le t \le D_{end}} \text{Expenses}$$
4. **Closing Balance**:
   $$\text{Closing Balance} = \text{Opening Balance} + \text{Period Credits} - \text{Period Expenses}$$
=======
# card-expense-python
>>>>>>> 3d1440ef10b49b016125e1ce8dc4abaf51b51838
