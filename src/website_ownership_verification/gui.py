"""Tkinter desktop interface for passive website evidence collection."""

from __future__ import annotations

import json
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from .analyzer import analyze_site
from .fetcher import FetchError
from .safety import UnsafeTargetError


class WebsiteOwnershipApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Website Ownership Verification | Za1ed7")
        self.root.geometry("820x680")
        self.root.minsize(700, 560)

        container = ttk.Frame(root, padding=16)
        container.pack(fill="both", expand=True)
        ttk.Label(container, text="Website Ownership Verification", font=("Segoe UI", 17, "bold")).pack(anchor="w")
        ttk.Label(
            container,
            text="Educational OSINT tool — collects public indicators, not legal proof of ownership.",
            wraplength=760,
        ).pack(anchor="w", pady=(4, 14))

        self.fields: dict[str, ttk.Entry] = {}
        field_specs = [
            ("Website URL", "url"),
            ("Organization name", "organization"),
            ("Registration ID (optional)", "registration_id"),
            ("Public phone number (optional)", "phone"),
            ("Director name (optional)", "director"),
        ]
        for label, key in field_specs:
            row = ttk.Frame(container)
            row.pack(fill="x", pady=4)
            ttk.Label(row, text=label, width=29).pack(side="left")
            entry = ttk.Entry(row)
            entry.pack(side="left", fill="x", expand=True)
            self.fields[key] = entry

        self.run_button = ttk.Button(container, text="Analyze website", command=self.start_analysis)
        self.run_button.pack(anchor="w", pady=12)
        self.status = tk.StringVar(value="Ready")
        ttk.Label(container, textvariable=self.status).pack(anchor="w", pady=(0, 6))

        output_frame = ttk.LabelFrame(container, text="Analysis report", padding=8)
        output_frame.pack(fill="both", expand=True)
        self.output = tk.Text(output_frame, wrap="word", height=18, state="disabled")
        scrollbar = ttk.Scrollbar(output_frame, orient="vertical", command=self.output.yview)
        self.output.configure(yscrollcommand=scrollbar.set)
        self.output.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def start_analysis(self):
        values = {key: entry.get().strip() for key, entry in self.fields.items()}
        if not values["url"] or not values["organization"]:
            messagebox.showwarning("Missing information", "Website URL and organization name are required.")
            return
        self.run_button.configure(state="disabled")
        self.status.set("Retrieving the public website…")
        threading.Thread(target=self._worker, args=(values,), daemon=True).start()

    def _worker(self, values: dict[str, str]):
        try:
            result = analyze_site(
                values["url"], values["organization"],
                registration_id=values["registration_id"] or None,
                phone=values["phone"] or None,
                director=values["director"] or None,
            )
            rendered = json.dumps(result, indent=2, ensure_ascii=False)
            status = f"Finished — evidence score: {result['evidence_score']}/100 ({result['evidence_label']})"
            self.root.after(0, self._show_result, rendered, status)
        except (ValueError, FetchError, UnsafeTargetError) as exc:
            self.root.after(0, self._show_error, str(exc))
        except Exception as exc:  # defensive UI boundary
            self.root.after(0, self._show_error, f"Unexpected error: {exc}")

    def _show_result(self, rendered: str, status: str):
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", rendered)
        self.output.configure(state="disabled")
        self.status.set(status)
        self.run_button.configure(state="normal")

    def _show_error(self, message: str):
        self.status.set("Analysis failed")
        self.run_button.configure(state="normal")
        messagebox.showerror("Analysis failed", message)


def main() -> None:
    root = tk.Tk()
    WebsiteOwnershipApp(root)
    root.mainloop()
