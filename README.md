# Contact Manager GUI

<img src="https://img.shields.io/badge/Python-3.12%2B-blue" alt="Python">
<img src="https://img.shields.io/badge/UI-CustomTkinter-green" alt="UI">
<img src="https://github.com/devshree-sachin-surve/contact-manager-gui/actions/workflows/ci.yml/badge.svg" alt="CI">
<img src="https://img.shields.io/badge/license-MIT-lightgrey" alt="License">

**Problem.** Managing contacts in plain text or spreadsheets lacks instant search, validation, and visual recognition. **Contact Manager GUI** is a Python phone-book style desktop app with photo attachments, automatic name-initials avatars, auto-capitalized contact names, regex validation, and JSON persistence.

## Demo

<p align="center">
  <img src="docs/contacts_demo_1.png" alt="Contact Book Light Mode" width="380">
  <img src="docs/contacts_demo_2.png" alt="Contact Book Dark Mode" width="380">
</p>

## Architecture

```mermaid
flowchart LR
    UI[CustomTkinter GUI<br/>app/gui.py] --> Store[ContactStore<br/>app/contact_store.py]
    Store --> Format[Auto-Capitalize Names & Initials]
    Store --> Regex[Regex Phone & Optional Email Check]
    Store --> DB[(Local JSON<br/>data/contacts.json)]
    Tests[pytest Suite<br/>tests/test_contact_store.py] --> Store
```

## Tech Stack

| Layer | Technology |
| :--- | :--- |
| Language | Python 3.12+ |
| Desktop UI | CustomTkinter 5.2+ & Pillow |
| Storage | Local JSON (`data/contacts.json`, gitignored) |
| Testing | `pytest` |
| CI/CD | GitHub Actions (`.github/workflows/ci.yml`) |

## Key Features

* **Photo Attachment & Initials Fallback:** Attach a profile picture to any contact; when no photo is set, a circular badge displays the contact's initials automatically.
* **Smart Phone-Book Formatting:** Auto-capitalizes the first letter of every word in a contact's name (`"asha patil"` → `"Asha Patil"`).
* **Regex Validation & Optional Email:** Enforces 10–15 digit phone numbers via regex, allows email to be optional, and validates email format with regex when provided.
* **Live Search & Category Filter:** Instant filtering by name, phone, email, or category (`Personal`, `Work`, `Family`, `Other`).
* **Automated Tests:** Headless `pytest` suite covering formatting, regex validation, CRUD, and JSON recovery.

## Run Locally

```bash
git clone https://github.com/devshree-sachin-surve/contact-manager-gui.git
cd contact-manager-gui
pip install -r requirements.txt
python main.py
```

Run tests:

```bash
pytest -v
```

## What I Learned

* Combining regex validation, string formatting, and Pillow circular image masking with a decoupled `ContactStore` backend so all core rules stay testable in CI.
