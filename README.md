# VendorBridge ERP

VendorBridge is a premium Procurement & Vendor Management ERP system built on a modern **Django + Jinja2 + HTMX + Alpine.js** stack. It features role-based access control, Request for Quotation (RFQ) bidding cycles, quotation comparison matrices, approval workflows, combined purchase order & invoicing sheets, immutable audit logging, and reporting dashboards.

---

## 1. Project Directory Layout

The project is structured into modular backend apps and unified frontend static files/templates:

```
vendorbridge/
├── apps/                          # Django Application Modules
│   ├── accounts/                  # User accounts, login/logout, roles
│   ├── activity/                  # Notification feeds & immutable audit logs
│   ├── approvals/                 # Single-focus approval reviews stepper
│   ├── dashboard/                 # Role-customized statistics & quick links
│   ├── invoices/                  # Tax calculations & payment recordings
│   ├── purchase_orders/           # Combined PO & Invoice documents
│   ├── quotations/                # Price submits & comparison matrix
│   ├── reports/                   # Spend graphs & vendor KPI charts
│   ├── rfq/                       # Step-wizard RFQ creation
│   └── vendors/                   # Partner profiles & live status updates
│
├── static/                        # Static Assets
│   ├── css/
│   │   ├── base.css               # Variables, colors, resets, typography
│   │   ├── layout.css             # Collapsible sidebars, headers, content grids
│   │   ├── components.css         # Custom buttons, badge status, timelines, toasts
│   │   ├── forms.css              # Alignments, focus states, split auth
│   │   └── print.css              # Document print templates (A4 margins)
│   └── js/
│       ├── main.js                # Event handlers, dropdowns, modal controls
│       ├── charts.js              # Chart.js initializers
│       ├── compare.js             # Table comparison lowest cost highlights
│       ├── invoice.js             # Document window printing triggers
│       └── htmx-extensions.js     # CSRF injections for HTMX AJAX
│
└── templates/                     # Global View Templates (Jinja2)
    ├── base.html                  # Master viewport frame (sidebar, topbar, toast grids)
    ├── base/                      # Layout partial fragments
    ├── accounts/                  # Sign in / registration
    ├── activity/                  # Notifications & immutable logs
    ├── approvals/                 # Cost approvals stepper
    ├── dashboard/                 # Overview tiles
    ├── invoices/                  # Invoice reviews & print layout
    ├── purchase_orders/           # PO reviews & combined pages
    ├── quotations/                # Price entries & horizontal compare matrices
    ├── reports/                   # Spend reports
    ├── rfq/                       # RFQ list & multi-row create wizards
    └── vendors/                   # Vendor lists & detail tabs
```

---

## 2. Tech Stack

- **Core Framework:** Django 4.2.x
- **Frontend Interactivity:** HTMX (live filtering, dynamic swaps) & Alpine.js (lightweight inline states, modal overlays)
- **Styling:** Vanilla CSS3 (modular sheets utilizing the "Slate Mint" palette)
- **Icons:** FontAwesome v6 (icons)
- **Graphs:** Chart.js (analytics line & bar charts)
- **Date Picking:** Flatpickr

---

## 3. Development Setup

### Prerequisite: Python
Make sure Python 3.10+ is installed on your local machine.

### 1. Initialize Virtual Environment & Install Requirements
Create the virtual environment, activate it, and install required libraries:
```bash
# Create virtual environment
python -m venv venv

# Activate on Windows Powershell
.\venv\Scripts\Activate.ps1

# Install package dependencies
pip install -r requirements.txt
```

### 2. Database Migrations
Initialize the local SQLite database:
```bash
python manage.py migrate
```

### 3. Load Seed Data
Populate the database with mock roles, category catalogs, partner vendors, and sample RFQ records:
```bash
python manage.py seed_data
```

Seeded credentials (all passwords are `admin123`):
* **Admin:** `admin@vendorbridge.com`
* **Procurement Officer:** `officer@vendorbridge.com`
* **Manager / Approver:** `manager@vendorbridge.com`
* **Vendor representative:** `vendor@vendorbridge.com`

### 4. Run Development Server
Start the local web server:
```bash
python manage.py runserver
```
Open your browser and navigate to `http://127.0.0.1:8000/` to explore the workspace.

---

## 4. Key UI Implementation details

- **Unified CSS Variables:** Global parameters and colors are defined in `static/css/base.css`. Modifying colors or theme modes will propagate throughout the application.
- **Dynamic Timelines:** Steppers (found on dashboards and approvals) utilize dotted/dashed vertical indicators built on pure CSS pseudo-selectors.
- **HTMX Keyup Search:** Vendor list queries live-update using delayed keystroke triggers.
- **Document Print Layout:** PO and Invoice detail views are formatted to automatically strip out sidebars/headers and adjust to clean A4 widths on `window.print()` activation.
