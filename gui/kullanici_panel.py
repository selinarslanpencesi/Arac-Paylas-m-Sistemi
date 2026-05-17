import tkinter as tk
from tkinter import ttk, messagebox
import sys, os
from PIL import Image, ImageTk

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui.theme import *
from models.arac import Arac
from models.kullanici import Kullanici
from models.kiralama import Kiralama

class KullaniciPanel(tk.Tk):
    def __init__(self, kullanici: Kullanici):
        super().__init__()
        self.kullanici = kullanici
        self.title(f"DriveRose – {kullanici.tam_ad}")
        self.configure(bg=BG_MAIN)
        
        try:
            self.state("zoomed")
        except:
            self.attributes("-zoomed", True)
            
        configure_styles()
        self._build()

    def _build(self):
        navbar = tk.Frame(self, bg=ROSE_DEEP, padx=20, pady=10)
        navbar.pack(fill="x")
        tk.Label(navbar, text="🌸 DriveRose",
                 font=("Georgia", 16, "bold"), fg=WHITE, bg=ROSE_DEEP).pack(side="left")
        tk.Label(navbar, text=f"👤 {self.kullanici.tam_ad}",
                 font=FONT_SMALL, fg=ROSE_LIGHT, bg=ROSE_DEEP).pack(side="right", padx=(0,12))
        make_button(navbar, "Çıkış", self._cikis, style="outline", width=8).pack(side="right")

        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=16, pady=12)

        tab_araclar = tk.Frame(self.nb, bg=BG_MAIN)
        tab_kirala  = tk.Frame(self.nb, bg=BG_MAIN)
        tab_profil  = tk.Frame(self.nb, bg=BG_MAIN)

        self.nb.add(tab_araclar, text="  🚗  Araçlar  ")
        self.nb.add(tab_kirala,  text="  📋  Kiralamalarım  ")
        self.nb.add(tab_profil,  text="  👤  Profilim  ")

        self._tab_araclar(tab_araclar)
        self._tab_kiralamalarim(tab_kirala)
        self._tab_profil(tab_profil)

        self.nb.bind("<<NotebookTabChanged>>", self._on_tab_changed)

    def _on_tab_changed(self, event=None):
        try:
            idx = self.nb.index("current")
            if idx == 0 and hasattr(self, 'arac_tree'):
                self._arac_listesini_yukle()
            elif idx == 1 and hasattr(self, 'benim_kirala_tree'):
                self._kiralamalarim_listesini_yukle()
            elif idx == 2 and hasattr(self, 'profil_parent'):
                self._profil_yukle()
        except Exception:
            pass

    # ── Araçlar Sekmesi ───────────────────────────────────────────────
    def _tab_araclar(self, parent):
        fbar = tk.Frame(parent, bg=BG_MAIN)
        fbar.pack(side="top", fill="x", padx=16, pady=10)
        
        make_button(fbar, "🔄 Listeyi Yenile", self._arac_listesini_yukle,
                    style="outline", width=16).pack(side="left")

        make_button(fbar, "🗓  Seçili Aracı Kirala",
                    self._kiralama_penceresi, width=24).pack(side="right")

        frame = tk.Frame(parent, bg=BG_MAIN)
        frame.pack(side="top", fill="both", expand=True, padx=16, pady=(0, 16))

        style = ttk.Style()
        style.configure("Arac.Treeview", rowheight=70)
        
        style.layout("Arac.Treeview.Item",
                     [('Treeitem.padding', {'sticky': 'nswe', 'children':
                         [('Treeitem.indicator', {'side': 'left', 'sticky': ''}),
                          ('Treeitem.image', {'side': 'left', 'sticky': ''}),
                          ('Treeitem.text', {'side': 'left', 'sticky': ''}),
                          ]})])

        cols = ("Marka/Model", "Yıl", "KM", "Yakıt", "Vites", "Fiyat/Gün", "Durum")

        self.arac_tree = ttk.Treeview(frame, columns=cols, show="tree headings", style="Arac.Treeview")
        self.arac_tree.heading("#0", text="Görsel")
        self.arac_tree.column("#0", width=120, anchor="center")

        w_map = {"Marka/Model":160,"Yıl":60,"KM":90,"Yakıt":80,"Vites":80,"Fiyat/Gün":100,"Durum":80}
        for col in cols:
            self.arac_tree.heading(col, text=col)
            self.arac_tree.column(col, width=w_map[col], anchor="center")
            
        sb = ttk.Scrollbar(frame, orient="vertical", command=self.arac_tree.yview)
        self.arac_tree.configure(yscrollcommand=sb.set)
        self.arac_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self._arac_listesini_yukle()

    def _arac_listesini_yukle(self):
        if not hasattr(self, 'arac_tree'): return
        for item in self.arac_tree.get_children():
            self.arac_tree.delete(item)
            
        if not hasattr(self, 'arac_resimleri'):
            self.arac_resimleri = {}
        self.arac_resimleri.clear()

        for r in Arac.hepsini_getir():
            durum = "✅ Müsait" if r["musait_mi"] else "🔴 Kirada"
            tag   = "musait"  if r["musait_mi"] else "kirada"

            tk_resim = ""
            foto_yolu = r.get("foto_yolu") if isinstance(r, dict) else r["foto_yolu"]
            
            if foto_yolu and os.path.exists(foto_yolu):
                try:
                    img = Image.open(foto_yolu)
                    img = img.resize((100, 60)) 
                    tk_resim = ImageTk.PhotoImage(img)
                    self.arac_resimleri[r["arac_id"]] = tk_resim 
                except: pass

            self.arac_tree.insert("", "end", iid=r["arac_id"],
                image=tk_resim if tk_resim else "",
                values=(f"{r['marka']} {r['model']}",
                        r["yil"] or "-",
                        f"{r['kilometre']:,} km",
                        r["yakit_tipi"] or "-",
                        r["vites_tipi"] or "-",
                        f"₺{float(r['gunluk_fiyat']):,.0f}",
                        durum),
                tags=(tag,))
                
        self.arac_tree.tag_configure("musait", background="#F0FFF6")
        self.arac_tree.tag_configure("kirada", background="#FFF5F5")

    # ── ARAÇ KİRALA PENCERESİ ──────────────────────────
    def _kiralama_penceresi(self):
        sel = self.arac_tree.selection()
        if not sel:
            messagebox.showwarning("Seçim", "Lütfen bir araç seçin.")
            return
        arac = Arac.id_ile_getir(int(sel[0]))
        if not arac or not arac.musait_mi:
            messagebox.showwarning("Hata", "Bu araç şu an kiralanabilir durumda değil.")
            return

        win = tk.Toplevel(self)
        win.title("Araç Kirala")
        win.configure(bg=BG_MAIN)
        win.resizable(False, False)
        
        # Açıklama metni uzun olabileceği için pencere boyu uzatıldı (620 -> 680)
        center_window(win, 460, 680)

        card = make_card(win, padx=20, pady=20)
        card.pack(fill="both", expand=True, padx=20, pady=16)

        if hasattr(arac, "foto_yolu") and arac.foto_yolu and os.path.exists(arac.foto_yolu):
            try:
                img = Image.open(arac.foto_yolu)
                img = img.resize((280, 160))
                win.popup_resim = ImageTk.PhotoImage(img) 
                tk.Label(card, image=win.popup_resim, bg=BG_CARD).pack(pady=(0, 15))
            except: pass

        tk.Label(card, text=f"{arac.marka} {arac.model}",
                 font=FONT_H2, fg=ROSE_DEEP, bg=BG_CARD).pack()
                 
        # --- EKLENEN KISIM: AÇIKLAMA METNİ ---
        if hasattr(arac, "aciklama") and arac.aciklama:
            tk.Label(card, text=arac.aciklama, font=FONT_BODY, fg=TEXT_MID, bg=BG_CARD,
                     wraplength=380, justify="center").pack(pady=(4, 0))
        # -------------------------------------

        tk.Label(card, text=f"Günlük Kiralama Bedeli: ₺{arac.gunluk_fiyat:,.0f}",
                 font=FONT_SMALL, fg=TEXT_LIGHT, bg=BG_CARD).pack(pady=(4,16))

        tk.Label(card, text="Kiralama Süresi (Gün)",
                 font=FONT_BODY, fg=TEXT_DARK, bg=BG_CARD).pack()

        gun_var = tk.IntVar(value=1)
        gun_frame = tk.Frame(card, bg=BG_CARD)
        gun_frame.pack(pady=12)

        total_label = tk.Label(card, text="", font=("Georgia", 16, "bold"),
                               fg=ROSE_DEEP, bg=BG_CARD)

        def guncelle(*_):
            toplam = Kiralama.fiyat_hesapla(arac.gunluk_fiyat, gun_var.get())
            total_label.config(text=f"Toplam Ödenecek: ₺{toplam:,.0f}")

        tk.Button(gun_frame, text="−", font=FONT_BOLD, bg=ROSE_DEEP,
                  fg=WHITE, relief="flat", width=3, cursor="hand2",
                  command=lambda: (gun_var.set(max(1, gun_var.get()-1)), guncelle())).pack(side="left")
        tk.Label(gun_frame, textvariable=gun_var, font=("Georgia", 20, "bold"), 
                 fg=ROSE_DEEP, bg=BG_CARD, width=4).pack(side="left")
        tk.Button(gun_frame, text="+", font=FONT_BOLD, bg=ROSE_DEEP,
                  fg=WHITE, relief="flat", width=3, cursor="hand2",
                  command=lambda: (gun_var.set(min(30, gun_var.get()+1)), guncelle())).pack(side="left")
        
        total_label.pack(pady=10)
        guncelle()

        def onayla():
            gun = gun_var.get()
            toplam = Kiralama.fiyat_hesapla(arac.gunluk_fiyat, gun)
            k = Kiralama(kullanici_id=self.kullanici.kullanici_id,
                         arac_id=arac.arac_id, gun_sayisi=gun, toplam_fiyat=toplam)
            k.kiralama_baslat()
            messagebox.showinfo("Başarılı", f"{arac.marka} {gun} günlüğüne kiralandı!")
            win.destroy()
            self._arac_listesini_yukle()

        make_button(card, "✓  Kiralamayı Onayla", onayla, width=30).pack(pady=(15,5))
        make_button(card, "İptal Et", win.destroy, style="outline", width=30).pack(pady=5)

    # ── Kiralamalarım Sekmesi ──────────────────────────────────────────
    def _tab_kiralamalarim(self, parent):
        tk.Label(parent, text="Kiralama Geçmişim",
                 font=FONT_H2, fg=ROSE_DEEP, bg=BG_MAIN).pack(anchor="w", padx=16, pady=10)

        cols = ("Araç", "Başlangıç", "Bitiş", "Gün", "Toplam", "Durum")
        frame = tk.Frame(parent, bg=BG_MAIN)
        frame.pack(fill="both", expand=True, padx=16)

        self.benim_kirala_tree = ttk.Treeview(frame, columns=cols, show="headings")
        for col, w in zip(cols, [160,140,140,50,100,100]):
            self.benim_kirala_tree.heading(col, text=col)
            self.benim_kirala_tree.column(col, width=w, anchor="center")
        sb = ttk.Scrollbar(frame, orient="vertical", command=self.benim_kirala_tree.yview)
        self.benim_kirala_tree.configure(yscrollcommand=sb.set)
        self.benim_kirala_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self._kiralamalarim_listesini_yukle()

    def _kiralamalarim_listesini_yukle(self):
        if not hasattr(self, 'benim_kirala_tree'): return
        for i in self.benim_kirala_tree.get_children():
            self.benim_kirala_tree.delete(i)
        for r in self.kullanici.kiralama_gecmisi():
            self.benim_kirala_tree.insert("", "end", values=(
                f"{r['marka']} {r['model']}",
                r["baslangic_saat"] or "-",
                r["bitis_saat"] or "-",
                r["gun_sayisi"],
                f"₺{float(r['toplam_fiyat']):,.0f}",
                r["durum"]
            ))

    # ── Profil Sekmesi ve Güncelleme ──────────────────────────────────
    def _tab_profil(self, parent):
        self.profil_parent = parent
        self._profil_yukle()

    def _profil_yukle(self):
        for w in self.profil_parent.winfo_children():
            w.destroy()

        k = self.kullanici
        outer = tk.Frame(self.profil_parent, bg=BG_MAIN)
        outer.pack(expand=True)

        card = make_card(outer, padx=32, pady=28)
        card.pack(padx=40, pady=20)

        av_frame = tk.Frame(card, bg=ROSE_LIGHT, width=64, height=64)
        av_frame.pack_propagate(False)
        av_frame.pack(pady=(0,12))
        initials = (k.ad[0]+k.soyad[0]).upper() if k.ad and k.soyad else "?"
        tk.Label(av_frame, text=initials, font=("Georgia", 20, "bold"),
                 fg=ROSE_DEEP, bg=ROSE_LIGHT).place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(card, text=k.tam_ad, font=FONT_H2, fg=ROSE_DEEP, bg=BG_CARD).pack()
        tk.Label(card, text="Kullanıcı", font=FONT_SMALL, fg=TEXT_MID, bg=BG_CARD).pack(pady=(2,16))

        tk.Frame(card, bg=BORDER, height=1).pack(fill="x", pady=(0,14))

        def bilgi_satiri(lbl, val, kilitli=False):
            row = tk.Frame(card, bg=BG_CARD)
            row.pack(fill="x", pady=4)
            tk.Label(row, text=lbl, font=FONT_SMALL, fg=TEXT_MID, bg=BG_CARD, width=14, anchor="w").pack(side="left")
            if kilitli:
                tk.Label(row, text="🔒 Değiştirilemez", font=FONT_SMALL,
                         fg=TEXT_LIGHT, bg=ROSE_LIGHT, padx=6, pady=2).pack(side="right")
            else:
                tk.Label(row, text=val or "—", font=FONT_BOLD, fg=TEXT_DARK, bg=BG_CARD).pack(side="right")

        bilgi_satiri("Ad Soyad", k.tam_ad)
        bilgi_satiri("E-posta", k.email)
        bilgi_satiri("Telefon", k.telefon)
        bilgi_satiri("TC Kimlik", k.tc_no, kilitli=True)
        bilgi_satiri("Ehliyet No", k.ehliyet_no, kilitli=True)

        tk.Frame(card, bg=BORDER, height=1).pack(fill="x", pady=14)
        make_button(card, "✏  Bilgileri Güncelle", self._profil_guncelle_penceresi, width=26).pack()

    def _profil_guncelle_penceresi(self):
        k = self.kullanici
        win = tk.Toplevel(self)
        win.title("Profil Güncelle")
        win.configure(bg=BG_MAIN)
        win.resizable(False, False)
        
        center_window(win, 380, 540)

        card = make_card(win, padx=26, pady=24)
        card.pack(fill="both", expand=True, padx=20, pady=16)
        tk.Label(card, text="Bilgileri Güncelle", font=FONT_H2, fg=ROSE_DEEP, bg=BG_CARD).pack(pady=(0,14))

        fields = [("Ad", k.ad), ("Soyad", k.soyad), ("E-posta", k.email), ("Telefon", k.telefon or "")]
        vars_ = []
        for lbl, val in fields:
            tk.Label(card, text=lbl, font=FONT_SMALL, fg=TEXT_MID, bg=BG_CARD).pack(anchor="w")
            v = tk.StringVar(value=val)
            vars_.append(v)
            e = make_entry(card, width=34)
            e.config(textvariable=v)
            e.pack(fill="x", pady=(2,8))

        def kaydet():
            k.bilgileri_guncelle(ad=vars_[0].get().strip(), soyad=vars_[1].get().strip(),
                                 email=vars_[2].get().strip(), telefon=vars_[3].get().strip())
            messagebox.showinfo("Başarılı", "Profiliniz güncellendi.")
            win.destroy()
            self.title(f"DriveRose – {k.tam_ad}")
            self._profil_yukle() # Arayüzü de anında güncelle

        make_button(card, "✓ Bilgileri Güncelle", kaydet, width=28).pack(pady=(10,10))
        
        tk.Frame(card, bg=BORDER, height=1).pack(fill="x", pady=10)
        tk.Label(card, text="Tehlikeli Bölge", font=FONT_SMALL, fg=ROSE_DEEP, bg=BG_CARD).pack()
        make_button(card, "🗑 Hesabımı Kalıcı Olarak Sil", self._hesap_sil, style="danger", width=28).pack(pady=(5,0))

    def _hesap_sil(self):
        if Kullanici.aktif_kiralamasi_var_mi(self.kullanici.kullanici_id):
            messagebox.showerror(
                "İşlem Engellendi", 
                "Şu an devam eden (aktif) bir araç kiralamanız bulunmaktadır.\n\n"
                "Hesabınızı silebilmek için öncelikle aracı teslim etmeniz ve kiralama sürenizin dolması gerekmektedir."
            )
            return

        onay = messagebox.askyesno("Hesabı Sil", 
            "Hesabınızı ve tüm kiralama geçmişinizi kalıcı olarak silmek istediğinize emin misiniz?\n\nBu işlem geri alınamaz!", icon='warning')

        if onay:
            try:
                Kullanici.sil(self.kullanici.kullanici_id)
                messagebox.showinfo("Hoşçakalın", "Hesabınız başarıyla silindi.")
                self._cikis() 
            except Exception as e:
                messagebox.showerror("Hata", f"Silme hatası: {e}")

    def _cikis(self):
        self.destroy()
        from gui.giris import GirisEkrani
        GirisEkrani().mainloop()