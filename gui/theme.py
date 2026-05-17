import tkinter as tk
from tkinter import ttk

# ── Renk Paleti (Rose Gold + Glassmorphism hissi) ─────────────────────────
BG_MAIN      = "#FFF0F3"      # Ana arka plan
BG_CARD      = "#FFF8FA"      # Kart arka planı
BG_INPUT     = "#FFFFFF"      # Giriş alanları
ROSE         = "#FFC0CB"      # Ana rose tonu
ROSE_DARK    = "#E8889A"      # Orta rose
ROSE_DEEP    = "#C45C72"      # Koyu rose / accent
ROSE_LIGHT   = "#FFE4EA"      # Çok açık rose
GOLD_ACCENT  = "#D4A0A8"      # Rose-gold vurgu
TEXT_DARK    = "#3A1A22"      # Koyu metin
TEXT_MID     = "#7A4A55"      # Orta metin
TEXT_LIGHT   = "#B07080"      # Açık metin
BORDER       = "#F4C8D0"      # Kenarlık
DANGER       = "#E07070"      # Kırmızı (kirada)
WHITE        = "#FFFFFF"

# ── Font tanımları ─────────────────────────────────────────────────────────
FONT_TITLE   = ("Georgia", 18, "bold")
FONT_SUB     = ("Georgia", 13, "italic")
FONT_H2      = ("Georgia", 14, "bold")
FONT_BODY    = ("Segoe UI", 11)
FONT_SMALL   = ("Segoe UI", 9)
FONT_BOLD    = ("Segoe UI", 11, "bold")

def configure_styles():
    """ttk stillerini ayarlar"""
    style = ttk.Style()
    style.theme_use("clam")

    # Frame
    style.configure("Card.TFrame",
                    background=BG_CARD,
                    relief="flat",
                    borderwidth=1)
    style.configure("Main.TFrame", background=BG_MAIN)

    # Label
    style.configure("TLabel", background=BG_CARD, foreground=TEXT_DARK,
                    font=FONT_BODY)
    style.configure("Title.TLabel", font=FONT_TITLE, foreground=ROSE_DEEP,
                    background=BG_MAIN)
    style.configure("Sub.TLabel", font=FONT_SUB, foreground=TEXT_MID,
                    background=BG_MAIN)
    style.configure("H2.TLabel", font=FONT_H2, foreground=ROSE_DEEP,
                    background=BG_CARD)
    style.configure("Small.TLabel", font=FONT_SMALL, foreground=TEXT_LIGHT,
                    background=BG_CARD)
    style.configure("Muted.TLabel", font=FONT_BODY, foreground=TEXT_MID,
                    background=BG_CARD)
    style.configure("Lock.TLabel", font=FONT_SMALL, foreground=TEXT_LIGHT,
                    background=ROSE_LIGHT)

    # Button (Ana – dolu)
    style.configure("Rose.TButton",
                    background=ROSE_DEEP, foreground=WHITE,
                    font=FONT_BOLD, relief="flat",
                    borderwidth=0, padding=(10, 8))
    style.map("Rose.TButton",
              background=[("active", ROSE_DARK), ("pressed", "#A84060")],
              foreground=[("active", WHITE)])

    # Button (Outline)
    style.configure("Outline.TButton",
                    background=BG_CARD, foreground=ROSE_DEEP,
                    font=FONT_BOLD, relief="solid",
                    borderwidth=1, padding=(10, 8))
    style.map("Outline.TButton",
              background=[("active", ROSE_LIGHT)],
              foreground=[("active", ROSE_DEEP)])

    # Button (Danger/İptal)
    style.configure("Danger.TButton",
                    background=DANGER, foreground=WHITE,
                    font=FONT_BOLD, relief="flat",
                    borderwidth=0, padding=(10, 8))
    style.map("Danger.TButton", background=[("active", "#C05050")])

    # Entry
    style.configure("TEntry",
                    fieldbackground=BG_INPUT,
                    foreground=TEXT_DARK,
                    bordercolor=BORDER,
                    lightcolor=BORDER,
                    darkcolor=BORDER,
                    insertcolor=ROSE_DEEP,
                    font=FONT_BODY)

    # Notebook sekmeler
    style.configure("TNotebook", background=BG_MAIN, borderwidth=0)
    style.configure("TNotebook.Tab",
                    background=ROSE_LIGHT,
                    foreground=TEXT_MID,
                    font=FONT_BODY,
                    padding=(12, 6))
    style.map("TNotebook.Tab",
              background=[("selected", ROSE_DEEP), ("active", ROSE)],
              foreground=[("selected", WHITE), ("active", TEXT_DARK)])

    # Treeview
    style.configure("Treeview",
                    background=BG_CARD,
                    fieldbackground=BG_CARD,
                    foreground=TEXT_DARK,
                    font=FONT_BODY,
                    rowheight=30,
                    borderwidth=0)
    style.configure("Treeview.Heading",
                    background=ROSE_LIGHT,
                    foreground=ROSE_DEEP,
                    font=FONT_BOLD,
                    relief="flat")
    style.map("Treeview",
              background=[("selected", ROSE)],
              foreground=[("selected", TEXT_DARK)])

    # Scrollbar
    style.configure("TScrollbar",
                    background=ROSE_LIGHT,
                    troughcolor=BG_CARD,
                    arrowcolor=ROSE_DEEP,
                    borderwidth=0)

    # Combobox
    style.configure("TCombobox",
                    fieldbackground=BG_INPUT,
                    background=BG_INPUT,
                    foreground=TEXT_DARK,
                    font=FONT_BODY)

    # Separator
    style.configure("Rose.TSeparator", background=BORDER)


def center_window(win, w, h):
    """Pencereyi ekranın ortasına konumlandırır"""
    win.update_idletasks()
    x = (win.winfo_screenwidth() - w) // 2
    y = (win.winfo_screenheight() - h) // 2
    win.geometry(f"{w}x{h}+{x}+{y}")


def make_card(parent, **kw):
    """Yuvarlak köşeli kart frame döndürür"""
    frame = tk.Frame(parent,
                     bg=BG_CARD,
                     relief="flat",
                     bd=0,
                     highlightthickness=1,
                     highlightbackground=BORDER,
                     **kw)
    return frame


def make_entry(parent, show=None, width=30):
    """Stillendirilmiş Entry döndürür"""
    entry = tk.Entry(parent,
                     font=FONT_BODY,
                     bg=BG_INPUT,
                     fg=TEXT_DARK,
                     relief="solid",
                     bd=1,
                     highlightthickness=1,
                     highlightcolor=ROSE_DARK,
                     highlightbackground=BORDER,
                     insertbackground=ROSE_DEEP,
                     width=width)
    if show:
        entry.config(show=show)
    return entry


def make_button(parent, text, command, style="rose", width=20):
    configs = {
        "rose":    (ROSE_DEEP, WHITE, ROSE_DARK),
        "outline": (BG_CARD, ROSE_DEEP, ROSE_LIGHT),
        "danger":  (DANGER, WHITE, "#C05050"),
    }
    bg, fg, abg = configs.get(style, configs["rose"])
    btn = tk.Button(parent,
                    text=text,
                    command=command,
                    font=FONT_BOLD,
                    bg=bg, fg=fg,
                    activebackground=abg,
                    activeforeground=fg,
                    relief="flat",
                    bd=0,
                    cursor="hand2",
                    width=width,
                    pady=6)
    return btn


def stat_card(parent, label, value, bg=ROSE_LIGHT):
    """Dashboard istatistik kartı"""
    f = tk.Frame(parent, bg=bg, padx=16, pady=12,
                 highlightthickness=1, highlightbackground=BORDER)
    tk.Label(f, text=str(value), font=("Georgia", 22, "bold"),
             fg=ROSE_DEEP, bg=bg).pack()
    tk.Label(f, text=label.upper(), font=FONT_SMALL,
             fg=TEXT_MID, bg=bg).pack()
    return f