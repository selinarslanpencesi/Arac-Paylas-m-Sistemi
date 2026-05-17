import tkinter as tk
from tkinter import messagebox
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui.theme import *
from models.kullanici import Kullanici

class GirisEkrani(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("DriveRose – Giriş")
        self.configure(bg=BG_MAIN)
        self.resizable(False, False)
        center_window(self, 420, 540)
        configure_styles()
        self._build()

    def _build(self):
        # ── Üst logo alanı ────────────────────────────────────────────
        top = tk.Frame(self, bg=BG_MAIN)
        top.pack(pady=(40, 24))
        tk.Label(top, text="🌸", font=("Segoe UI Emoji", 34),
                 bg=BG_MAIN).pack()
        tk.Label(top, text="DriveRose",
                 font=("Georgia", 22, "bold"),
                 fg=ROSE_DEEP, bg=BG_MAIN).pack()
        tk.Label(top, text="ARAÇ PAYLAŞIM SİSTEMİ",
                 font=("Segoe UI", 9), fg=GOLD_ACCENT,
                 bg=BG_MAIN).pack(pady=2)

        # ── Kart ──────────────────────────────────────────────────────
        card = make_card(self, padx=32, pady=28)
        card.pack(fill="x", padx=40)

        tk.Label(card, text="Giriş Yap", font=FONT_H2,
                 fg=ROSE_DEEP, bg=BG_CARD).pack(anchor="w", pady=(0, 16))

        # E-posta
        tk.Label(card, text="E-posta", font=FONT_SMALL,
                 fg=TEXT_MID, bg=BG_CARD).pack(anchor="w")
        self.email_var = tk.StringVar()
        e1 = make_entry(card, width=32)
        e1.config(textvariable=self.email_var)
        e1.pack(fill="x", pady=(2, 10))
        e1.insert(0, "admin@driverose.com")

        # Şifre
        tk.Label(card, text="Şifre", font=FONT_SMALL,
                 fg=TEXT_MID, bg=BG_CARD).pack(anchor="w")
        self.sifre_var = tk.StringVar()
        e2 = make_entry(card, show="•", width=32)
        e2.config(textvariable=self.sifre_var)
        e2.pack(fill="x", pady=(2, 20))
        e2.insert(0, "admin123")

        make_button(card, "Giriş Yap", self._giris, width=32).pack(fill="x")

        # Ayraç
        sep = tk.Frame(card, bg=BORDER, height=1)
        sep.pack(fill="x", pady=16)

        make_button(card, "Yeni Hesap Oluştur",
                    self._kayita_git, style="outline", width=32).pack(fill="x")

    def _giris(self):
        email = self.email_var.get().strip()
        sifre = self.sifre_var.get().strip()
        
        if not email or not sifre:
            messagebox.showwarning("Eksik Bilgi", "E-posta ve şifre boş bırakılamaz.")
            return
            
        kullanici, mesaj = Kullanici.giris_yap(email, sifre)
        
        # Eğer kullanıcı bulunamazsa veya şifre yanlışsa ekranda hata penceresi (popup) çıkar
        if not kullanici:
            messagebox.showerror("Giriş Başarısız", mesaj)
            return
            
        self.destroy()
        if kullanici.rol == "admin":
            from gui.admin_panel import AdminPanel
            AdminPanel(kullanici).mainloop()
        else:
            from gui.kullanici_panel import KullaniciPanel
            KullaniciPanel(kullanici).mainloop()

    def _kayita_git(self):
        self.destroy()
        from gui.kayit import KayitEkrani
        KayitEkrani().mainloop()