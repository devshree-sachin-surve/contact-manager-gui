import json
import re
from pathlib import Path
from typing import Any, Dict, List


EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_REGEX = re.compile(r"^\+?\d{10,15}$")


def format_contact_name(name: str) -> str:
    """Auto-capitalize the first letter of every word like a phone contact book."""
    words = name.strip().split()
    if not words:
        raise ValueError("Contact name cannot be empty.")
    return " ".join(word.capitalize() for word in words)


def get_initials(name: str) -> str:
    """Return up to 2 uppercase initials from a contact's name."""
    words = [w for w in name.strip().split() if w]
    if not words:
        return "?"
    if len(words) == 1:
        return words[0][0].upper()
    return (words[0][0] + words[-1][0]).upper()


def normalize_phone(phone: str) -> str:
    """Validate phone number with regex after stripping spaces, dashes, and parentheses."""
    cleaned = re.sub(r"[\s\-()]", "", phone.strip())
    if not PHONE_REGEX.match(cleaned):
        raise ValueError("Phone number must contain 10 to 15 digits (optional leading +).")
    return cleaned


def validate_email(email: str) -> str:
    """Email is optional; when provided, validate against EMAIL_REGEX."""
    cleaned = email.strip()
    if cleaned and not EMAIL_REGEX.match(cleaned):
        raise ValueError("Please enter a valid email address.")
    return cleaned


class ContactStore:
    """Manages contacts with auto-capitalization, regex validation, photo paths, and JSON storage."""

    def __init__(self, data_file: str | Path = "data/contacts.json") -> None:
        self.data_file = Path(data_file)
        self.contacts: List[Dict[str, Any]] = self._load_contacts()

    def _load_contacts(self) -> List[Dict[str, Any]]:
        if self.data_file.exists():
            try:
                raw = json.loads(self.data_file.read_text(encoding="utf-8"))
                if isinstance(raw, list):
                    valid: List[Dict[str, Any]] = []
                    for item in raw:
                        if isinstance(item, dict) and "id" in item and "name" in item and "phone" in item:
                            item.setdefault("email", "")
                            item.setdefault("category", "Personal")
                            item.setdefault("image_path", "")
                            valid.append(item)
                    return valid
            except (json.JSONDecodeError, OSError):
                pass
        return []

    def save(self) -> None:
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        self.data_file.write_text(
            json.dumps(self.contacts, indent=2), encoding="utf-8"
        )

    def _next_id(self) -> int:
        if not self.contacts:
            return 1
        return max(int(c["id"]) for c in self.contacts) + 1

    def add_contact(
        self,
        name: str,
        phone: str,
        email: str = "",
        category: str = "Personal",
        image_path: str = "",
    ) -> Dict[str, Any]:
        clean_name = format_contact_name(name)
        clean_phone = normalize_phone(phone)
        clean_email = validate_email(email)
        clean_category = category.strip() or "Personal"
        clean_image = image_path.strip()

        if any(c["phone"] == clean_phone for c in self.contacts):
            raise ValueError(f"A contact with phone '{clean_phone}' already exists.")

        contact = {
            "id": self._next_id(),
            "name": clean_name,
            "phone": clean_phone,
            "email": clean_email,
            "category": clean_category,
            "image_path": clean_image,
        }
        self.contacts.append(contact)
        self.save()
        return contact

    def update_contact(
        self,
        contact_id: int,
        name: str,
        phone: str,
        email: str = "",
        category: str = "Personal",
        image_path: str = "",
    ) -> Dict[str, Any]:
        target = self.get_contact(contact_id)
        clean_name = format_contact_name(name)
        clean_phone = normalize_phone(phone)
        clean_email = validate_email(email)
        clean_category = category.strip() or "Personal"
        clean_image = image_path.strip()

        if any(
            c["phone"] == clean_phone and c["id"] != contact_id
            for c in self.contacts
        ):
            raise ValueError(f"A contact with phone '{clean_phone}' already exists.")

        target["name"] = clean_name
        target["phone"] = clean_phone
        target["email"] = clean_email
        target["category"] = clean_category
        target["image_path"] = clean_image
        self.save()
        return target

    def delete_contact(self, contact_id: int) -> None:
        target = self.get_contact(contact_id)
        self.contacts.remove(target)
        self.save()

    def get_contact(self, contact_id: int) -> Dict[str, Any]:
        for contact in self.contacts:
            if contact["id"] == contact_id:
                return contact
        raise KeyError(f"Contact ID {contact_id} not found.")

    def list_contacts(self, category: str | None = None) -> List[Dict[str, Any]]:
        items = self.contacts
        if category and category != "All":
            items = [c for c in items if c.get("category") == category]
        return sorted(items, key=lambda c: c["name"].lower())

    def search_contacts(
        self, query: str, category: str | None = None
    ) -> List[Dict[str, Any]]:
        q = query.strip().lower()
        base = self.list_contacts(category=category)
        if not q:
            return base
        return [
            c
            for c in base
            if q in c["name"].lower()
            or q in c["phone"].lower()
            or q in c.get("email", "").lower()
            or q in c.get("category", "").lower()
        ]
