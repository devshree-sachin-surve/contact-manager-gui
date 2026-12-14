from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from PIL import Image, ImageDraw

from app.contact_store import ContactStore, get_initials

ctk.set_appearance_mode("Light")

BG_COLOR = ("#F4F7FB", "#10161D")
SURFACE_COLOR = ("#E8EFF7", "#18212B")
CARD_COLOR = ("#FFFFFF", "#1F2A36")
BORDER_COLOR = ("#CBD8E6", "#2D3C4D")
TEXT_MAIN = ("#142130", "#E8F0F8")
TEXT_MUTED = ("#5B6E82", "#8FA3B8")
ACCENT = ("#2563EB", "#3B82F6")
ACCENT_HOVER = ("#1D4ED8", "#2563EB")
DANGER_HOVER = ("#FEE2E2", "#451A1A")
DANGER_TEXT = ("#DC2626", "#F87171")

CATEGORIES = ["Personal", "Work", "Family", "Other"]
AVATAR_COLORS = ["#2563EB", "#0D9488", "#7C3AED", "#DB2777", "#D97706", "#059669"]


def make_circular_avatar(image_path: str, size: int = 44) -> ctk.CTkImage | None:
    path = Path(image_path)
    if not image_path or not path.exists():
        return None
    try:
        img = Image.open(path).convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
        mask = Image.new("L", (size, size), 0)
        draw = ImageDraw.Draw(mask)
        draw.ellipse((0, 0, size, size), fill=255)
        img.putalpha(mask)
        return ctk.CTkImage(light_image=img, dark_image=img, size=(size, size))
    except OSError:
        return None


class ContactManagerApp(ctk.CTk):
    def __init__(self, data_file: str = "data/contacts.json") -> None:
        super().__init__()
        self.store = ContactStore(data_file=data_file)
        self.selected_id: int | None = None
        self.selected_image_path: str = ""
        self._avatar_refs: list[ctk.CTkImage] = []

        self.title("Devify Contact Book")
        self.geometry("790x650")
        self.minsize(720, 580)
        self.configure(fg_color=BG_COLOR)

        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 10))

        ctk.CTkLabel(
            header,
            text="Contact Book",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=TEXT_MAIN,
        ).pack(side="left")

        self.count_label = ctk.CTkLabel(
            header,
            text="0 Contacts",
            font=ctk.CTkFont(size=13),
            text_color=TEXT_MUTED,
        )
        self.count_label.pack(side="right", padx=(0, 12))

        self.theme_switch = ctk.CTkSwitch(
            header,
            text="Dark Mode",
            command=self.toggle_theme,
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=TEXT_MUTED,
            progress_color=ACCENT,
        )
        self.theme_switch.pack(side="right")

        # Main 2-column layout
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=24, pady=(4, 20))
        body.grid_columnconfigure(0, weight=1)
        body.grid_columnconfigure(1, weight=2)
        body.grid_rowconfigure(0, weight=1)

        # Left Form Card
        form_card = ctk.CTkFrame(
            body,
            corner_radius=16,
            fg_color=CARD_COLOR,
            border_width=1,
            border_color=BORDER_COLOR,
        )
        form_card.grid(row=0, column=0, sticky="nsew", padx=(0, 14))

        self.form_title = ctk.CTkLabel(
            form_card,
            text="Add New Contact",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=TEXT_MAIN,
        )
        self.form_title.pack(anchor="w", padx=18, pady=(18, 10))

        self.name_entry = self._make_input(form_card, "Full Name * (auto-capitalized)")
        self.phone_entry = self._make_input(form_card, "Phone Number *")
        self.email_entry = self._make_input(form_card, "Email (optional)")

        ctk.CTkLabel(
            form_card,
            text="Category",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=TEXT_MUTED,
        ).pack(anchor="w", padx=18, pady=(6, 4))

        self.category_menu = ctk.CTkOptionMenu(
            form_card,
            values=CATEGORIES,
            height=36,
            corner_radius=10,
            fg_color=SURFACE_COLOR,
            button_color=ACCENT,
            button_hover_color=ACCENT_HOVER,
            text_color=TEXT_MAIN,
        )
        self.category_menu.set("Personal")
        self.category_menu.pack(fill="x", padx=18, pady=(0, 12))

        # Photo Attachment Row
        photo_row = ctk.CTkFrame(form_card, fg_color="transparent")
        photo_row.pack(fill="x", padx=18, pady=(0, 6))

        ctk.CTkButton(
            photo_row,
            text="Attach Photo",
            height=34,
            corner_radius=10,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=SURFACE_COLOR,
            hover_color=BORDER_COLOR,
            text_color=TEXT_MAIN,
            command=self.choose_photo,
        ).pack(side="left", fill="x", expand=True, padx=(0, 6))

        ctk.CTkButton(
            photo_row,
            text="Clear",
            width=58,
            height=34,
            corner_radius=10,
            font=ctk.CTkFont(size=12),
            fg_color="transparent",
            hover_color=DANGER_HOVER,
            text_color=DANGER_TEXT,
            border_width=1,
            border_color=BORDER_COLOR,
            command=self.clear_photo,
        ).pack(side="right")

        self.photo_label = ctk.CTkLabel(
            form_card,
            text="No photo (uses name initials)",
            font=ctk.CTkFont(size=11),
            text_color=TEXT_MUTED,
            anchor="w",
        )
        self.photo_label.pack(fill="x", padx=18, pady=(0, 14))

        self.save_btn = ctk.CTkButton(
            form_card,
            text="Save Contact",
            height=40,
            corner_radius=10,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            text_color="#FFFFFF",
            command=self.save_contact,
        )
        self.save_btn.pack(fill="x", padx=18, pady=(0, 8))

        self.clear_form_btn = ctk.CTkButton(
            form_card,
            text="Reset Form",
            height=36,
            corner_radius=10,
            font=ctk.CTkFont(size=13),
            fg_color=SURFACE_COLOR,
            hover_color=BORDER_COLOR,
            text_color=TEXT_MAIN,
            command=self.reset_form,
        )
        self.clear_form_btn.pack(fill="x", padx=18, pady=(0, 18))

        # Right Search + List Panel
        right_panel = ctk.CTkFrame(body, fg_color="transparent")
        right_panel.grid(row=0, column=1, sticky="nsew")

        search_bar = ctk.CTkFrame(right_panel, fg_color="transparent")
        search_bar.pack(fill="x", pady=(0, 12))

        self.search_entry = ctk.CTkEntry(
            search_bar,
            placeholder_text="Search by name, phone, or email...",
            height=40,
            corner_radius=12,
            fg_color=CARD_COLOR,
            border_color=BORDER_COLOR,
            text_color=TEXT_MAIN,
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.search_entry.bind("<KeyRelease>", lambda _e: self.render_contacts())

        self.filter_menu = ctk.CTkOptionMenu(
            search_bar,
            values=["All"] + CATEGORIES,
            width=110,
            height=40,
            corner_radius=12,
            fg_color=CARD_COLOR,
            button_color=ACCENT,
            button_hover_color=ACCENT_HOVER,
            text_color=TEXT_MAIN,
            command=lambda _v: self.render_contacts(),
        )
        self.filter_menu.set("All")
        self.filter_menu.pack(side="right")

        self.list_frame = ctk.CTkScrollableFrame(
            right_panel,
            corner_radius=16,
            fg_color=SURFACE_COLOR,
            border_width=1,
            border_color=BORDER_COLOR,
        )
        self.list_frame.pack(fill="both", expand=True)

        self.render_contacts()

    def _make_input(self, parent: ctk.CTkFrame, placeholder: str) -> ctk.CTkEntry:
        entry = ctk.CTkEntry(
            parent,
            placeholder_text=placeholder,
            height=38,
            corner_radius=10,
            fg_color=SURFACE_COLOR,
            border_color=BORDER_COLOR,
            text_color=TEXT_MAIN,
        )
        entry.pack(fill="x", padx=18, pady=6)
        return entry

    def choose_photo(self) -> None:
        file_path = filedialog.askopenfilename(
            title="Select Contact Photo",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.webp")],
        )
        if file_path:
            self.selected_image_path = file_path
            self.photo_label.configure(text=f"Photo: {Path(file_path).name}")

    def clear_photo(self) -> None:
        self.selected_image_path = ""
        self.photo_label.configure(text="No photo (uses name initials)")

    def toggle_theme(self) -> None:
        if self.theme_switch.get() == 1:
            ctk.set_appearance_mode("Dark")
            self.theme_switch.configure(text="Light Mode")
        else:
            ctk.set_appearance_mode("Light")
            self.theme_switch.configure(text="Dark Mode")

    def reset_form(self) -> None:
        self.selected_id = None
        self.form_title.configure(text="Add New Contact")
        self.save_btn.configure(text="Save Contact")
        self.name_entry.delete(0, tk.END)
        self.phone_entry.delete(0, tk.END)
        self.email_entry.delete(0, tk.END)
        self.category_menu.set("Personal")
        self.clear_photo()

    def load_into_form(self, contact: dict) -> None:
        self.selected_id = contact["id"]
        self.form_title.configure(text="Edit Contact")
        self.save_btn.configure(text="Update Contact")
        self.name_entry.delete(0, tk.END)
        self.name_entry.insert(0, contact["name"])
        self.phone_entry.delete(0, tk.END)
        self.phone_entry.insert(0, contact["phone"])
        self.email_entry.delete(0, tk.END)
        self.email_entry.insert(0, contact.get("email", ""))
        self.category_menu.set(contact.get("category", "Personal"))

        img_path = contact.get("image_path", "")
        if img_path and Path(img_path).exists():
            self.selected_image_path = img_path
            self.photo_label.configure(text=f"Photo: {Path(img_path).name}")
        else:
            self.clear_photo()

    def save_contact(self) -> None:
        name = self.name_entry.get()
        phone = self.phone_entry.get()
        email = self.email_entry.get()
        category = self.category_menu.get()

        try:
            if self.selected_id is None:
                self.store.add_contact(name, phone, email, category, self.selected_image_path)
            else:
                self.store.update_contact(
                    self.selected_id, name, phone, email, category, self.selected_image_path
                )
        except ValueError as err:
            messagebox.showwarning("Validation Error", str(err))
            return

        self.reset_form()
        self.render_contacts()

    def delete_contact(self, contact: dict) -> None:
        confirm = messagebox.askyesno(
            "Delete Contact", f"Delete '{contact['name']}'?"
        )
        if confirm:
            self.store.delete_contact(contact["id"])
            if self.selected_id == contact["id"]:
                self.reset_form()
            self.render_contacts()

    def render_contacts(self) -> None:
        for widget in self.list_frame.winfo_children():
            widget.destroy()
        self._avatar_refs.clear()

        query = self.search_entry.get()
        category = self.filter_menu.get()
        results = self.store.search_contacts(query, category=category)
        total = len(self.store.contacts)
        self.count_label.configure(text=f"{total} Contact{'s' if total != 1 else ''}")

        if not results:
            ctk.CTkLabel(
                self.list_frame,
                text="No contacts found. Add one using the form!",
                font=ctk.CTkFont(size=14),
                text_color=TEXT_MUTED,
            ).pack(pady=140)
            return

        for contact in results:
            card = ctk.CTkFrame(
                self.list_frame,
                corner_radius=12,
                fg_color=CARD_COLOR,
                border_width=1,
                border_color=BORDER_COLOR,
            )
            card.pack(fill="x", pady=5, padx=4)

            # Avatar: Attached photo or auto-generated initials badge
            avatar_img = make_circular_avatar(contact.get("image_path", ""), size=44)
            if avatar_img is not None:
                self._avatar_refs.append(avatar_img)
                ctk.CTkLabel(card, text="", image=avatar_img).pack(side="left", padx=(12, 4), pady=10)
            else:
                color = AVATAR_COLORS[contact["id"] % len(AVATAR_COLORS)]
                badge = ctk.CTkLabel(
                    card,
                    text=get_initials(contact["name"]),
                    width=44,
                    height=44,
                    corner_radius=22,
                    fg_color=color,
                    text_color="#FFFFFF",
                    font=ctk.CTkFont(size=15, weight="bold"),
                )
                badge.pack(side="left", padx=(12, 4), pady=10)

            info = ctk.CTkFrame(card, fg_color="transparent")
            info.pack(side="left", fill="both", expand=True, padx=10, pady=10)

            ctk.CTkLabel(
                info,
                text=f"{contact['name']}  •  {contact['category']}",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=TEXT_MAIN,
                anchor="w",
            ).pack(fill="x")

            details = contact["phone"]
            if contact.get("email"):
                details += f"  |  {contact['email']}"
            ctk.CTkLabel(
                info,
                text=details,
                font=ctk.CTkFont(size=12),
                text_color=TEXT_MUTED,
                anchor="w",
            ).pack(fill="x")

            ctk.CTkButton(
                card,
                text="Del",
                width=44,
                height=32,
                corner_radius=8,
                fg_color="transparent",
                hover_color=DANGER_HOVER,
                text_color=DANGER_TEXT,
                command=lambda c=contact: self.delete_contact(c),
            ).pack(side="right", padx=(2, 10))

            ctk.CTkButton(
                card,
                text="Edit",
                width=46,
                height=32,
                corner_radius=8,
                fg_color=SURFACE_COLOR,
                hover_color=BORDER_COLOR,
                text_color=TEXT_MAIN,
                command=lambda c=contact: self.load_into_form(c),
            ).pack(side="right", padx=4)


def run_gui(data_file: str = "data/contacts.json") -> None:
    app = ContactManagerApp(data_file=data_file)
    app.mainloop()
