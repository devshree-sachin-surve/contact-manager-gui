import pytest
from app.contact_store import ContactStore, format_contact_name, get_initials


@pytest.fixture
def store(tmp_path):
    return ContactStore(data_file=tmp_path / "contacts.json")


def test_auto_capitalize_name_and_initials():
    assert format_contact_name("  asha   patil ") == "Asha Patil"
    assert format_contact_name("devshree sachin surve") == "Devshree Sachin Surve"
    assert get_initials("Asha Patil") == "AP"
    assert get_initials("Asha") == "A"


def test_add_contact_optional_email_and_photo(tmp_path):
    db_file = tmp_path / "contacts.json"
    store = ContactStore(data_file=db_file)
    created = store.add_contact("asha patil", "+91 98765-43210")

    assert created["name"] == "Asha Patil"
    assert created["phone"] == "+919876543210"
    assert created["email"] == ""
    assert created["image_path"] == ""

    with_photo = store.add_contact(
        "rohan verma", "9123456789", "rohan@example.com", "Work", "photos/rohan.png"
    )
    assert with_photo["image_path"] == "photos/rohan.png"

    reloaded = ContactStore(data_file=db_file)
    assert len(reloaded.list_contacts()) == 2


def test_regex_validation_rejects_bad_inputs(store):
    with pytest.raises(ValueError):
        store.add_contact("   ", "9876543210")

    with pytest.raises(ValueError):
        store.add_contact("Asha", "12345")

    with pytest.raises(ValueError):
        store.add_contact("Asha", "98765-abcde")

    with pytest.raises(ValueError):
        store.add_contact("Asha", "9876543210", "not-an-email")


def test_duplicate_phone_rejected(store):
    store.add_contact("Asha", "9876543210")
    with pytest.raises(ValueError):
        store.add_contact("Rohan", "98765 43210")


def test_search_and_category_filter(store):
    store.add_contact("asha patil", "9876543210", "asha@work.com", "Work")
    store.add_contact("rohan verma", "9123456789", "rohan@home.com", "Family")

    assert len(store.search_contacts("asha")) == 1
    assert len(store.search_contacts("9123")) == 1
    assert len(store.search_contacts("", category="Work")) == 1


def test_update_and_delete_contact(store):
    c = store.add_contact("asha", "9876543210")
    updated = store.update_contact(
        c["id"], "asha patil", "9998887776", "asha@example.com", "Work", "img.png"
    )
    assert updated["name"] == "Asha Patil"
    assert updated["image_path"] == "img.png"

    store.delete_contact(c["id"])
    assert store.list_contacts() == []


def test_corrupt_json_recovers_cleanly(tmp_path):
    bad_file = tmp_path / "contacts.json"
    bad_file.write_text("{broken json", encoding="utf-8")

    store = ContactStore(data_file=bad_file)
    assert store.list_contacts() == []
