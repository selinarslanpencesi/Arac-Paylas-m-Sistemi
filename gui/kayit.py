import tkinter as tk
from tkinter import messagebox
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui.theme import *
from models.kullanici import Kullanici

class KayitEkrani(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("DriveRose – Kayıt Ol")
        self.configure(bg=BG_MAIN)
        center_window(self, 460, 780)
        configure_styles()
        self._build()

    def _build(self):
        # Logo
        top = tk.Frame(self, bg=BG_MAIN)
        top.pack(pady=(24, 16))
        tk.Label(top, text="DriveRose", font=("Georgia", 20, "bold"),
                 fg=ROSE_DEEP, bg=BG_MAIN).pack()
        tk.Label(top, text="YENİ HESAP OLUŞTUR", font=FONT_SMALL,
                 fg=GOLD_ACCENT, bg=BG_MAIN).pack(pady=2)

        # Ana kart
        card = make_card(self, padx=30, pady=24)
        card.pack(fill="x", padx=36)

        # Kişisel bilgiler bölümü
        tk.Label(card, text="Kişisel Bilgiler", font=FONT_H2,
                 fg=ROSE_DEEP, bg=BG_CARD).pack(anchor="w", pady=(0, 12))

        row1 = tk.Frame(card, bg=BG_CARD)
        row1.pack(fill="x", pady=(0, 6))
        self._field(row1, "Ad", "ad_var", side="left", expand=True)
        tk.Frame(row1, bg=BG_CARD, width=12).pack(side="left")
        self._field(row1, "Soyad", "soyad_var", side="left", expand=True)

        self._field(card, "E-posta", "email_var", full=True)
        self._field(card, "Telefon (opsiyonel)", "telefon_var", full=True)
        self._field(card, "Şifre", "sifre_var", full=True, secret=True)
        self._field(card, "Şifre Tekrar", "sifre2_var", full=True, secret=True)

        # Kimlik bilgileri – kilitli bölüm
        lock_frame = tk.Frame(card, bg=ROSE_LIGHT, bd=0,
                              highlightthickness=1, highlightbackground=ROSE)
        lock_frame.pack(fill="x", pady=(12, 0))
        lf_inner = tk.Frame(lock_frame, bg=ROSE_LIGHT, padx=12, pady=10)
        lf_inner.pack(fill="x")
        tk.Label(lf_inner, text="🔒  Kimlik Bilgileri (kayıt sonrası değiştirilemez)",
                 font=FONT_SMALL, fg=ROSE_DEEP, bg=ROSE_LIGHT).pack(anchor="w", pady=(0, 8))
        self._field(lf_inner, "TC Kimlik No", "tc_var", full=True, parent_bg=ROSE_LIGHT)
        self._field(lf_inner, "Ehliyet No", "ehliyet_var", full=True, parent_bg=ROSE_LIGHT)

        # Butonlar
        btn_frame = tk.Frame(card, bg=BG_CARD)
        btn_frame.pack(fill="x", pady=(16, 0))
        make_button(btn_frame, "Kayıt Ol", self._kaydet, width=20).pack(side="right")
        make_button(btn_frame, "← Giriş Ekranı",
                    self._geriye_don, style="outline", width=16).pack(side="left")

        # Hata
        self.msg_var = tk.StringVar()
        tk.Label(self, textvariable=self.msg_var,
                 font=FONT_SMALL, fg=DANGER, bg=BG_MAIN,
                 wraplength=400, justify="center").pack(pady=8)

    def _field(self, parent, label, var_name, full=False, secret=False,
               side=None, expand=False, parent_bg=None):
        bg = parent_bg or BG_CARD
        container = tk.Frame(parent, bg=bg)
        if full:
            container.pack(fill="x", pady=(0, 8))
        elif side:
            container.pack(side=side, fill="x", expand=expand)
        tk.Label(container, text=label, font=FONT_SMALL,
                 fg=TEXT_MID, bg=bg).pack(anchor="w")
        var = tk.StringVar()
        setattr(self, var_name, var)
        entry = make_entry(container, show="•" if secret else None,
                           width=28 if full else 14)
        entry.config(textvariable=var)
        entry.pack(fill="x" if full else None, pady=(2, 0))

    def _kaydet(self):
        ad      = self.ad_var.get().strip()
        soyad   = self.soyad_var.get().strip()
        email   = self.email_var.get().strip()
        telefon = self.telefon_var.get().strip()
        sifre   = self.sifre_var.get()
        sifre2  = self.sifre2_var.get()
        tc      = self.tc_var.get().strip()
        ehliyet = self.ehliyet_var.get().strip()

        if not all([ad, soyad, email, sifre, tc, ehliyet]):
            self.msg_var.set("Lütfen zorunlu alanları doldurun.")
            return
        if sifre != sifre2:
            self.msg_var.set("Şifreler uyuşmuyor.")
            return
        if len(sifre) < 6:
            self.msg_var.set("Şifre en az 6 karakter olmalıdır.")
            return
        if len(tc) != 11 or not tc.isdigit():
            self.msg_var.set("TC Kimlik No 11 haneli sayı olmalıdır.")
            return

        k = Kullanici(ad=ad, soyad=soyad, email=email,
                      telefon=telefon, tc_no=tc, ehliyet_no=ehliyet)
        basarili, mesaj = k.kaydet(sifre)
        if basarili:
            messagebox.showinfo("Başarılı", "Hesabınız oluşturuldu! Giriş yapabilirsiniz.")
            self._geriye_don()
        else:
            self.msg_var.set(mesaj)

    def _geriye_don(self):
        self.destroy()
        from gui.giris import GirisEkrani
        GirisEkrani().mainloop()
