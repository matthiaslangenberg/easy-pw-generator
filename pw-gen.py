import secrets
import string
import tkinter as tk
from tkinter import ttk, messagebox


class PasswordGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Passwort Generator")
        self.root.geometry("700x520")
        self.root.minsize(700, 520)

        self._build_ui()

    def _build_ui(self):
        main = ttk.Frame(self.root, padding=12)
        main.pack(fill="both", expand=True)

        title = ttk.Label(main, text="Passwort Generator", font=("Arial", 16, "bold"))
        title.pack(anchor="w", pady=(0, 4))

        security_note = ttk.Label(main, text="Sichere Zufallsquelle aktiv (secrets).")
        security_note.pack(anchor="w", pady=(0, 8))

        settings = ttk.LabelFrame(main, text="Einstellungen", padding=10)
        settings.pack(fill="x")

        # Länge
        ttk.Label(settings, text="Passwortlänge:").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=4)
        self.length_var = tk.IntVar(value=16)
        self.length_spin = ttk.Spinbox(settings, from_=4, to=256, textvariable=self.length_var, width=10)
        self.length_spin.grid(row=0, column=1, sticky="w", pady=4)

        # Anzahl
        ttk.Label(settings, text="Anzahl Passwörter:").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=4)
        self.count_var = tk.IntVar(value=5)
        self.count_spin = ttk.Spinbox(settings, from_=1, to=100, textvariable=self.count_var, width=10)
        self.count_spin.grid(row=1, column=1, sticky="w", pady=4)

        # Optionen
        self.use_lower_var = tk.BooleanVar(value=True)
        self.use_upper_var = tk.BooleanVar(value=True)
        self.use_digits_var = tk.BooleanVar(value=True)
        self.use_special_var = tk.BooleanVar(value=True)
        self.exclude_similar_var = tk.BooleanVar(value=False)

        ttk.Checkbutton(settings, text="Kleinbuchstaben", variable=self.use_lower_var).grid(
            row=0, column=2, sticky="w", padx=(30, 0), pady=4
        )
        ttk.Checkbutton(settings, text="Großbuchstaben", variable=self.use_upper_var).grid(
            row=0, column=3, sticky="w", padx=(12, 0), pady=4
        )
        ttk.Checkbutton(settings, text="Zahlen", variable=self.use_digits_var).grid(
            row=1, column=2, sticky="w", padx=(30, 0), pady=4
        )
        ttk.Checkbutton(settings, text="Sonderzeichen", variable=self.use_special_var).grid(
            row=1, column=3, sticky="w", padx=(12, 0), pady=4
        )
        ttk.Checkbutton(settings, text="Ähnliche Zeichen ausschließen (O/0, I/l/1)", variable=self.exclude_similar_var).grid(
            row=2, column=0, columnspan=4, sticky="w", pady=(8, 4)
        )

        # Buttons
        button_frame = ttk.Frame(main)
        button_frame.pack(fill="x", pady=12)

        ttk.Button(button_frame, text="Generieren", command=self.generate_passwords).pack(side="left")
        ttk.Button(button_frame, text="Markiertes kopieren", command=self.copy_selected).pack(side="left", padx=8)
        ttk.Button(button_frame, text="Alle kopieren", command=self.copy_all).pack(side="left")

        # Ausgabe
        output_frame = ttk.LabelFrame(main, text="Ergebnis", padding=10)
        output_frame.pack(fill="both", expand=True)

        self.output = tk.Text(output_frame, wrap="none", font=("Consolas", 11))
        self.output.pack(fill="both", expand=True)

        # Status
        self.status_var = tk.StringVar(value="Bereit. Sichere Zufallsquelle aktiv.")
        status = ttk.Label(main, textvariable=self.status_var)
        status.pack(anchor="w", pady=(8, 0))

    def _build_charset(self):
        charset = ""

        lower = string.ascii_lowercase
        upper = string.ascii_uppercase
        digits = string.digits
        special = "!@#$%^&*()-_=+[]{};:,.?/|~"

        if self.exclude_similar_var.get():
            similar_chars = "O0Il1"
            lower = "".join(c for c in lower if c not in similar_chars)
            upper = "".join(c for c in upper if c not in similar_chars)
            digits = "".join(c for c in digits if c not in similar_chars)

        if self.use_lower_var.get():
            charset += lower
        if self.use_upper_var.get():
            charset += upper
        if self.use_digits_var.get():
            charset += digits
        if self.use_special_var.get():
            charset += special

        return charset, {
            "lower": lower if self.use_lower_var.get() else "",
            "upper": upper if self.use_upper_var.get() else "",
            "digits": digits if self.use_digits_var.get() else "",
            "special": special if self.use_special_var.get() else "",
        }

    def _generate_one_password(self, length, groups):
        active_groups = [chars for chars in groups.values() if chars]
        if not active_groups:
            raise ValueError("Mindestens eine Zeichengruppe muss ausgewählt sein.")

        if length < len(active_groups):
            raise ValueError(
                f"Passwortlänge zu kurz. Mindestens {len(active_groups)} Zeichen nötig, "
                f"damit jede gewählte Zeichengruppe vorkommt."
            )

        password_chars = []

        # Stelle sicher, dass jede gewählte Gruppe mindestens einmal vorkommt
        for group in active_groups:
            password_chars.append(secrets.choice(group))

        all_chars = "".join(active_groups)

        for _ in range(length - len(password_chars)):
            password_chars.append(secrets.choice(all_chars))

        secrets.SystemRandom().shuffle(password_chars)
        return "".join(password_chars)

    def generate_passwords(self):
        try:
            length = int(self.length_var.get())
            count = int(self.count_var.get())
        except ValueError:
            messagebox.showerror("Fehler", "Länge und Anzahl müssen Zahlen sein.")
            return

        if length < 4:
            messagebox.showerror("Fehler", "Die Passwortlänge muss mindestens 4 sein.")
            return

        if count < 1:
            messagebox.showerror("Fehler", "Die Anzahl muss mindestens 1 sein.")
            return

        charset, groups = self._build_charset()

        if not charset:
            messagebox.showerror("Fehler", "Du musst mindestens eine Zeichengruppe auswählen.")
            return

        try:
            passwords = [self._generate_one_password(length, groups) for _ in range(count)]
        except ValueError as e:
            messagebox.showerror("Fehler", str(e))
            return

        self.output.delete("1.0", tk.END)
        self.output.insert("1.0", "\n".join(passwords))
        self.status_var.set(f"{count} Passwort/Passwörter erzeugt.")

    def copy_selected(self):
        selected = self.output.get(tk.SEL_FIRST, tk.SEL_LAST) if self.output.tag_ranges(tk.SEL) else ""
        if not selected.strip():
            messagebox.showinfo("Hinweis", "Kein Text markiert.")
            return

        self.root.clipboard_clear()
        self.root.clipboard_append(selected)
        self.root.update()
        self.status_var.set("Markierter Text wurde kopiert.")

    def copy_all(self):
        content = self.output.get("1.0", tk.END).strip()
        if not content:
            messagebox.showinfo("Hinweis", "Es gibt noch nichts zu kopieren.")
            return

        self.root.clipboard_clear()
        self.root.clipboard_append(content)
        self.root.update()
        self.status_var.set("Alle Passwörter wurden kopiert.")


def main():
    root = tk.Tk()
    style = ttk.Style()

    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    app = PasswordGeneratorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()