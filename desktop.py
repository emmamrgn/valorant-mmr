import logging
import threading
from io import BytesIO

import requests
from dotenv import load_dotenv

load_dotenv()

import tkinter as tk
from tkinter import ttk

from PIL import Image, ImageTk

from src.mmr_markov import build_mmr_graph
from src.web import REGIONS


BACKGROUND = "#111214"
PANEL = "#191a1d"
RED = "#ff4655"
MUTED = "#9a9b9f"


class MMRDesktopApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Valorant Competitive Tracker")
        self.root.geometry("1120x760")
        self.root.minsize(860, 620)
        self.root.configure(bg=BACKGROUND)

        self.name_var = tk.StringVar()
        self.tag_var = tk.StringVar()
        self.region_var = tk.StringVar(value="Europe")
        self.status_var = tk.StringVar(value="Prêt à analyser ton historique.")
        self.original_image = None
        self.displayed_image = None
        self.resize_job = None

        self._configure_style()
        self._build_layout()

    def _configure_style(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(
            "MMR.TCombobox",
            fieldbackground="#121316",
            background="#25262a",
            foreground="#f3f3f2",
            arrowcolor="#f3f3f2",
            bordercolor="#393a40",
            lightcolor="#393a40",
            darkcolor="#393a40",
            padding=10,
        )
        style.map(
            "MMR.TCombobox",
            fieldbackground=[("readonly", "#121316")],
            foreground=[("readonly", "#f3f3f2")],
        )

    def _build_layout(self):
        header = tk.Frame(self.root, bg=BACKGROUND, padx=28, pady=18)
        header.pack(fill="x")
        tk.Label(
            header,
            text="◆  MMR TRACKER",
            bg=BACKGROUND,
            fg=RED,
            font=("TkDefaultFont", 13, "bold"),
        ).pack(side="left")
        tk.Label(
            header,
            text="APPLICATION LOCALE",
            bg=BACKGROUND,
            fg=MUTED,
            font=("TkDefaultFont", 9),
        ).pack(side="right")
        tk.Frame(self.root, bg="#303136", height=1).pack(fill="x", padx=28)

        content = tk.Frame(self.root, bg=BACKGROUND, padx=28, pady=24)
        content.pack(fill="both", expand=True)
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(0, weight=1)

        form = tk.Frame(content, bg=PANEL, padx=22, pady=22, width=290)
        form.grid(row=0, column=0, sticky="ns", padx=(0, 20))
        form.grid_propagate(False)

        tk.Label(
            form,
            text="ANALYSE DE PROGRESSION",
            bg=PANEL,
            fg=RED,
            font=("TkDefaultFont", 9, "bold"),
        ).pack(anchor="w", pady=(0, 10))
        tk.Label(
            form,
            text="Ton rang,\nen perspective.",
            justify="left",
            bg=PANEL,
            fg="#f3f3f2",
            font=("TkDefaultFont", 24, "bold"),
        ).pack(anchor="w", pady=(0, 24))

        self._label(form, "PSEUDO")
        self.name_entry = self._entry(form, self.name_var)
        self.name_entry.pack(fill="x", pady=(7, 16))

        self._label(form, "TAG")
        self.tag_entry = self._entry(form, self.tag_var)
        self.tag_entry.pack(fill="x", pady=(7, 16))

        self._label(form, "RÉGION")
        self.region_combo = ttk.Combobox(
            form,
            textvariable=self.region_var,
            values=list(REGIONS.values()),
            state="readonly",
            style="MMR.TCombobox",
        )
        self.region_combo.pack(fill="x", pady=(7, 22))

        self.calculate_button = tk.Button(
            form,
            text="ANALYSER LE CLASSEMENT",
            command=self.calculate,
            bg=RED,
            activebackground="#e83c4b",
            activeforeground="white",
            fg="white",
            relief="flat",
            cursor="hand2",
            font=("TkDefaultFont", 10, "bold"),
            padx=12,
            pady=13,
        )
        self.calculate_button.pack(fill="x")

        tk.Label(
            form,
            text="Un minimum de 10 matchs classés est nécessaire.",
            wraplength=240,
            justify="left",
            bg=PANEL,
            fg=MUTED,
            font=("TkDefaultFont", 9),
        ).pack(anchor="w", pady=(18, 0))

        chart_panel = tk.Frame(content, bg=PANEL, padx=18, pady=18)
        chart_panel.grid(row=0, column=1, sticky="nsew")
        chart_panel.grid_rowconfigure(1, weight=1)
        chart_panel.grid_columnconfigure(0, weight=1)

        self.chart_title = tk.Label(
            chart_panel,
            text="Progression compétitive",
            anchor="w",
            bg=PANEL,
            fg="#f3f3f2",
            font=("TkDefaultFont", 14, "bold"),
        )
        self.chart_title.grid(row=0, column=0, sticky="ew", pady=(0, 4))

        self.chart_area = tk.Frame(chart_panel, bg="#121316")
        self.chart_area.grid(row=1, column=0, sticky="nsew", pady=(12, 12))
        self.chart_area.grid_rowconfigure(0, weight=1)
        self.chart_area.grid_columnconfigure(0, weight=1)
        self.chart_label = tk.Label(
            self.chart_area,
            text="Ton graphique apparaîtra ici.",
            bg="#121316",
            fg=MUTED,
            font=("TkDefaultFont", 12),
        )
        self.chart_label.grid(row=0, column=0, sticky="nsew")
        self.chart_area.bind("<Configure>", self._schedule_image_resize)

        self.status_label = tk.Label(
            chart_panel,
            textvariable=self.status_var,
            anchor="w",
            bg=PANEL,
            fg=MUTED,
            font=("TkDefaultFont", 9),
        )
        self.status_label.grid(row=2, column=0, sticky="ew")

        tk.Label(
            self.root,
            text="ELO compétitif fourni par l'API · le MMR caché n'est pas accessible.",
            bg=BACKGROUND,
            fg=MUTED,
            font=("TkDefaultFont", 9),
            pady=12,
        ).pack(fill="x")

    @staticmethod
    def _label(parent, text):
        tk.Label(
            parent,
            text=text,
            bg=PANEL,
            fg="#c4c4c7",
            font=("TkDefaultFont", 9, "bold"),
        ).pack(anchor="w")

    @staticmethod
    def _entry(parent, variable):
        return tk.Entry(
            parent,
            textvariable=variable,
            bg="#121316",
            fg="#f3f3f2",
            insertbackground="#f3f3f2",
            relief="flat",
            highlightthickness=1,
            highlightbackground="#393a40",
            highlightcolor=RED,
            font=("TkDefaultFont", 11),
        )

    def calculate(self):
        name = self.name_var.get().strip()
        tag = self.tag_var.get().strip()
        region_name = self.region_var.get()
        region = next((code for code, label in REGIONS.items() if label == region_name), None)

        if not name or not tag or len(name) > 16 or len(tag) > 5 or "#" in name or "#" in tag:
            self._show_error("Entre un pseudo valide (16 caractères max) et un tag (5 caractères max).")
            return
        if region is None:
            self._show_error("Sélectionne une région valide.")
            return

        self.calculate_button.configure(state="disabled", text="ANALYSE EN COURS…")
        self.status_var.set("Récupération des matchs et calcul du graphique…")
        self.status_label.configure(fg=MUTED)
        threading.Thread(
            target=self._calculate_in_background,
            args=(name, tag, region),
            daemon=True,
        ).start()

    def _calculate_in_background(self, name, tag, region):
        try:
            image, radiant_threshold = build_mmr_graph(name, tag, region)
            image_data = image.getvalue()
        except (ValueError, RuntimeError, requests.exceptions.RequestException, ConnectionError, OSError) as exc:
            self.root.after(0, self._show_error, str(exc))
        except Exception:
            logging.exception("Erreur inattendue pendant le calcul MMR pour %s#%s", name, tag)
            self.root.after(
                0,
                self._show_error,
                "Erreur inattendue pendant le calcul. Consulte les logs pour plus de détails.",
            )
        else:
            self.root.after(0, self._show_result, image_data, name, tag, radiant_threshold)

    def _show_result(self, image_data, name, tag, radiant_threshold):
        self.original_image = Image.open(BytesIO(image_data)).copy()
        self.chart_title.configure(text=f"Progression compétitive — {name}#{tag}")
        self.status_var.set(f"Graphique généré · seuil Radiant régional : {radiant_threshold} RR")
        self.status_label.configure(fg="#60d394")
        self._schedule_image_resize()
        self.calculate_button.configure(state="normal", text="ANALYSER LE CLASSEMENT")

    def _show_error(self, message):
        self.status_var.set(message)
        self.status_label.configure(fg=RED)
        self.calculate_button.configure(state="normal", text="ANALYSER LE CLASSEMENT")

    def _schedule_image_resize(self, _event=None):
        if self.original_image is None:
            return
        if self.resize_job is not None:
            self.root.after_cancel(self.resize_job)
        self.resize_job = self.root.after(100, self._render_image)

    def _render_image(self):
        width = max(1, self.chart_area.winfo_width() - 24)
        height = max(1, self.chart_area.winfo_height() - 24)
        image = self.original_image.copy()
        image.thumbnail((width, height), Image.Resampling.LANCZOS)
        self.displayed_image = ImageTk.PhotoImage(image)
        self.chart_label.configure(image=self.displayed_image, text="")
        self.resize_job = None


def main():
    root = tk.Tk()
    MMRDesktopApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
