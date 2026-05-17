import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sys, os, shutil
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui.theme import *
from models.arac import Arac
from models.kullanici import Kullanici
from models.kiralama import Kiralama

class AdminPanel(tk.Tk):
    def __init__(self, kullanici: Kullanici):
        super().__init__()
        self.kullanici = kullanici
        self.title("DriveRose – Admin Panel")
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
        tk.Label(navbar, text="🌸 DriveRose  |  Admin",
                 font=("Georgia", 16, "bold"), fg=WHITE, bg=ROSE_DEEP).pack(side="left")
        make_button(navbar, "Çıkış", self._cikis, style="outline", width=8).pack(side="right")

        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=16, pady=12)

        tab_dash    = tk.Frame(self.nb, bg=BG_MAIN)
        tab_araclar = tk.Frame(self.nb, bg=BG_MAIN)
        tab_users   = tk.Frame(self.nb, bg=BG_MAIN)
        tab_kirala  = tk.Frame(self.nb, bg=BG_MAIN)

        self.nb.add(tab_dash,    text="  📊  Dashboard  ")
        self.nb.add(tab_araclar, text="  🚗  Araçlar  ")
        self.nb.add(tab_users,   text="  👥  Kullanıcılar  ")
        self.nb.add(tab_kirala,  text="  📋  Kiralamalar  ")

        self._tab_dashboard(tab_dash)
        self._tab_araclar(tab_araclar)
        self._tab_kullanicilar(tab_users)
        self._tab_kiralamalar(tab_kirala)

        self.nb.bind("<<NotebookTabChanged>>", self._on_tab_changed)

    def _on_tab_changed(self, event=None):
        try:
            idx = self.nb.index("current")
            if idx == 0 and hasattr(self, 'dash_parent'):
                self._dashboard_yukle()
            elif idx == 1 and hasattr(self, 'admin_arac_tree'):
                self._arac_listesini_yukle()
            elif idx == 2 and hasattr(self, 'user_tree'):
                self._kullanici_listesini_yukle()
            elif idx == 3 and hasattr(self, 'kirala_tree'):
                self._kiralama_listesini_yukle()
        except Exception:
            pass

    # ── Dashboard ────────────────────────────────────────────────────
    def _tab_dashboard(self, parent):
        self.dash_parent = parent
        self._dashboard_yukle()

    def _dashboard_yukle(self):
        for widget in self.dash_parent.winfo_children():
            widget.destroy()

        tk.Label(self.dash_parent, text="Dashboard", font=FONT_TITLE,
                 fg=ROSE_DEEP, bg=BG_MAIN).pack(anchor="w", padx=20, pady=(16,8))

        stats = Kiralama.dashboard_istatistik()
        grid  = tk.Frame(self.dash_parent, bg=BG_MAIN)
        grid.pack(padx=20, pady=8, anchor="w")

        items = [
            ("Toplam Araç",      stats["toplam_arac"]),
            ("Toplam Kullanıcı", stats["toplam_kullanici"]),
            ("Aktif Kiralama",   stats["aktif_kiralama"]),
            ("Bu Ay Gelir",      f"₺{stats['aylik_gelir']:,.0f}"),
        ]
        for i, (lbl, val) in enumerate(items):
            c = stat_card(grid, lbl, val)
            c.grid(row=0, column=i, padx=8, pady=4, sticky="nsew")
            grid.columnconfigure(i, weight=1)

        tk.Label(self.dash_parent, text="Son Kiralamalar", font=FONT_H2,
                 fg=ROSE_DEEP, bg=BG_MAIN).pack(anchor="w", padx=20, pady=(20,6))
        frame = tk.Frame(self.dash_parent, bg=BG_MAIN)
        frame.pack(fill="both", expand=True, padx=20)

        cols = ("Kullanıcı", "Araç", "Başlangıç", "Gün", "Toplam", "Durum")
        tree = ttk.Treeview(frame, columns=cols, show="headings", height=8)
        for col, w in zip(cols, [140,160,140,50,100,100]):
            tree.heading(col, text=col)
            tree.column(col, width=w)
        sb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        for r in Kiralama.tum_kiralamalar():
            tree.insert("", "end", values=(
                r["kullanici"], r["arac"],
                r["baslangic_saat"] or "-",
                r["gun_sayisi"],
                f"₺{float(r['toplam_fiyat']):,.0f}",
                r["durum"]
            ))

    # ── Araçlar ──────────────────────────────────────────────────────
    def _tab_araclar(self, parent):
        btn_bar = tk.Frame(parent, bg=BG_MAIN)
        btn_bar.pack(fill="x", padx=16, pady=10)
        make_button(btn_bar, "+ Yeni Araç Ekle",
                    self._arac_ekle_penceresi, width=18).pack(side="left")
        make_button(btn_bar, "✏ Düzenle",
                    self._arac_duzenle, style="outline", width=12).pack(side="left", padx=6)
        make_button(btn_bar, "🗑 Sil",
                    self._arac_sil, style="danger", width=10).pack(side="left")
        make_button(btn_bar, "🔄 Yenile",
                    self._arac_listesini_yukle, style="outline", width=10).pack(side="right")

        # Kategori sütunu silindi, diğerleri daha dengeli yayıldı
        cols = ("ID","Marka","Model","Yıl","KM","Yakıt","Vites","Fiyat/Gün","Durum")
        frame = tk.Frame(parent, bg=BG_MAIN)
        frame.pack(fill="both", expand=True, padx=16)

        self.admin_arac_tree = ttk.Treeview(frame, columns=cols, show="headings")
        widths = [40, 100, 100, 60, 90, 90, 90, 100, 90]
        for col, w in zip(cols, widths):
            self.admin_arac_tree.heading(col, text=col)
            self.admin_arac_tree.column(col, width=w)
        sb = ttk.Scrollbar(frame, orient="vertical", command=self.admin_arac_tree.yview)
        self.admin_arac_tree.configure(yscrollcommand=sb.set)
        self.admin_arac_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self._arac_listesini_yukle()

    def _arac_listesini_yukle(self):
        if not hasattr(self, 'admin_arac_tree'): return
        for i in self.admin_arac_tree.get_children():
            self.admin_arac_tree.delete(i)
        for r in Arac.hepsini_getir():
            self.admin_arac_tree.insert("", "end", iid=r["arac_id"],
                values=(r["arac_id"], r["marka"], r["model"],
                        r["yil"] or "-",
                        f"{r['kilometre']:,}",
                        r["yakit_tipi"] or "-",
                        r["vites_tipi"] or "-",
                        f"₺{float(r['gunluk_fiyat']):,.0f}",
                        "Müsait" if r["musait_mi"] else "Kirada"))

    def _arac_ekle_penceresi(self, arac=None):
        win = tk.Toplevel(self)
        win.title("Araç Ekle" if not arac else "Araç Düzenle")
        win.configure(bg=BG_MAIN)
        win.resizable(False, False)
        center_window(win, 440, 540) # Pencere boyutu kategori olmadığı için biraz küçültüldü

        canvas = tk.Canvas(win, bg=BG_MAIN, highlightthickness=0)
        sb     = ttk.Scrollbar(win, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        card = tk.Frame(canvas, bg=BG_CARD, padx=28, pady=24,
                        highlightthickness=1, highlightbackground=BORDER)
        canvas.create_window((0,0), window=card, anchor="nw")
        card.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        tk.Label(card, text="Araç Bilgileri", font=FONT_H2,
                 fg=ROSE_DEEP, bg=BG_CARD).pack(pady=(0,12))

        fields_cfg = [
            ("Marka",             "marka_var",   arac.marka           if arac else ""),
            ("Model",             "model_var",   arac.model           if arac else ""),
            ("Yıl",               "yil_var",     str(arac.yil)        if arac and arac.yil else ""),
            ("Kilometre",         "km_var",      str(arac.kilometre)  if arac else "0"),
            ("Yakıt Tipi",        "yakit_var",   arac.yakit_tipi      if arac else ""),
            ("Vites Tipi",        "vites_var",   arac.vites_tipi      if arac else ""),
            ("Günlük Fiyat (₺)",  "fiyat_var",   str(arac.gunluk_fiyat) if arac else ""),
            ("Açıklama",          "aciklama_var", arac.aciklama        if arac else ""),
        ]
        
        vars_ = {}
        for lbl, vname, default in fields_cfg:
            tk.Label(card, text=lbl, font=FONT_SMALL, fg=TEXT_MID, bg=BG_CARD).pack(anchor="w")
            v = tk.StringVar(value=default)
            vars_[vname] = v
            e = make_entry(card, width=36)
            e.config(textvariable=v)
            e.pack(fill="x", pady=(2,8))

        foto_yollar = []
        def foto_sec():
            paths = filedialog.askopenfilenames(
                title="Araç Fotoğrafları",
                filetypes=[("Resim", "*.jpg *.jpeg *.png *.webp")])
            foto_yollar.clear()
            foto_yollar.extend(paths)
            foto_lbl.config(text=f"{len(foto_yollar)} fotoğraf seçildi")

        foto_frame = tk.Frame(card, bg=BG_CARD)
        foto_frame.pack(fill="x", pady=(10, 0))
        make_button(foto_frame, "📷 Fotoğraf Seç", foto_sec, style="outline", width=16).pack(side="left")
        foto_lbl = tk.Label(foto_frame, text="Fotoğraf seçilmedi",
                            font=FONT_SMALL, fg=TEXT_MID, bg=BG_CARD)
        foto_lbl.pack(side="left", padx=8)

        def kaydet():
            try:
                yeni_arac = arac or Arac()
                yeni_arac.marka        = vars_["marka_var"].get().strip()
                yeni_arac.model        = vars_["model_var"].get().strip()
                yeni_arac.yil         = int(vars_["yil_var"].get() or 0)
                yeni_arac.kilometre   = int(vars_["km_var"].get() or 0)
                yeni_arac.yakit_tipi  = vars_["yakit_var"].get().strip()
                yeni_arac.vites_tipi  = vars_["vites_var"].get().strip()
                yeni_arac.gunluk_fiyat = float(vars_["fiyat_var"].get())
                yeni_arac.aciklama    = vars_["aciklama_var"].get().strip()
                
                if arac:
                    yeni_arac.guncelle()
                else:
                    yeni_arac.kaydet()
                
                foto_klasor = os.path.join(
                    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "assets", f"arac_{yeni_arac.arac_id}")
                os.makedirs(foto_klasor, exist_ok=True)
                
                for i, yol in enumerate(foto_yollar):
                    ext   = os.path.splitext(yol)[1]
                    hedef = os.path.join(foto_klasor, f"foto_{i+1}{ext}")
                    shutil.copy(yol, hedef)
                    yeni_arac.foto_ekle(hedef, ana_foto=(i == 0))
                    
                messagebox.showinfo("Başarılı", "Araç kaydedildi.")
                win.destroy()
                self._arac_listesini_yukle()
            except ValueError as e:
                messagebox.showerror("Hata", f"Geçersiz değer: {e}")

        make_button(card, "✓ Kaydet", kaydet, width=30).pack(pady=(16,0))

    def _arac_duzenle(self):
        sel = self.admin_arac_tree.selection()
        if not sel:
            messagebox.showwarning("Seçim", "Lütfen bir araç seçin.")
            return
        arac = Arac.id_ile_getir(int(sel[0]))
        if arac:
            self._arac_ekle_penceresi(arac=arac)

    def _arac_sil(self):
        sel = self.admin_arac_tree.selection()
        if not sel:
            messagebox.showwarning("Seçim", "Lütfen silmek için bir araç seçin.")
            return

        arac_id = int(sel[0])

        if Arac.kiralama_gecmisi_var_mi(arac_id):
            onay = messagebox.askyesno(
                "Geçmiş Kayıt Uyarısı", 
                "Bu aracın kiralama geçmişinde kayıtları bulunuyor.\n\n"
                "Eğer aracı silerseniz, bu araca ait kiralama geçmişi ve fotoğraflar da KALICI olarak silinecektir.\n\n"
                "Yine de silmek istiyor musunuz?",
                icon='warning'
            )
        else:
            onay = messagebox.askyesno("Silme Onayı", "Seçili aracı silmek istediğinize emin misiniz?")

        if onay:
            Arac.sil(arac_id)
            messagebox.showinfo("Başarılı", "Araç başarıyla sistemden kaldırıldı.")
            self._arac_listesini_yukle()

    # ── Kullanıcılar ─────────────────────────────────────────────────
    def _tab_kullanicilar(self, parent):
        btn_bar = tk.Frame(parent, bg=BG_MAIN)
        btn_bar.pack(fill="x", padx=16, pady=10)
        
        tk.Label(btn_bar, text="Kayıtlı Kullanıcılar", font=FONT_H2,
                 fg=ROSE_DEEP, bg=BG_MAIN).pack(side="left")
        
        make_button(btn_bar, "🗑 Kullanıcıyı Sil", 
                    self._kullanici_sil, style="danger", width=18).pack(side="right")

        cols = ("ID","Ad Soyad","E-posta","Telefon","TC No","Ehliyet No","Kayıt Tarihi")
        frame = tk.Frame(parent, bg=BG_MAIN)
        frame.pack(fill="both", expand=True, padx=16)

        self.user_tree = ttk.Treeview(frame, columns=cols, show="headings")
        for col, w in zip(cols, [40,140,160,110,110,100,130]):
            self.user_tree.heading(col, text=col)
            self.user_tree.column(col, width=w, anchor="center")
            
        sb = ttk.Scrollbar(frame, orient="vertical", command=self.user_tree.yview)
        self.user_tree.configure(yscrollcommand=sb.set)
        self.user_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self._kullanici_listesini_yukle()

    def _kullanici_listesini_yukle(self):
        if not hasattr(self, 'user_tree'): return
        for i in self.user_tree.get_children():
            self.user_tree.delete(i)
        for r in Kullanici.hepsini_getir():
            self.user_tree.insert("", "end", iid=r["kullanici_id"], values=(
                r["kullanici_id"],
                f"{r['ad']} {r['soyad']}",
                r["email"],
                r["telefon"] or "-",
                r["tc_no"],
                r["ehliyet_no"],
                r["kayit_tarihi"] or "-"
            ))

    def _kullanici_sil(self):
        sel = self.user_tree.selection()
        if not sel:
            messagebox.showwarning("Seçim", "Lütfen silmek için bir kullanıcı seçin.")
            return

        kullanici_id = int(sel[0])
        
        if kullanici_id == self.kullanici.kullanici_id:
            messagebox.showerror("Hata", "Kendi yönetici hesabınızı silemezsiniz!")
            return

        if Kullanici.aktif_kiralamasi_var_mi(kullanici_id):
            messagebox.showerror(
                "İşlem Engellendi", 
                "Bu kullanıcının şu an devam eden (aktif) bir kiralaması bulunmaktadır.\n\n"
                "Kullanıcıyı sistemden silebilmeniz için öncelikle 'Kiralamalar' sekmesinden ilgili kiralama işlemini bitirmeniz gerekmektedir."
            )
            return

        if Kullanici.kiralama_gecmisi_var_mi(kullanici_id):
            onay = messagebox.askyesno(
                "Geçmiş Kayıt Uyarısı",
                "Bu kullanıcının kiralama geçmişi bulunmaktadır.\n\n"
                "Kullanıcıyı silerseniz tüm kiralama geçmişi de KALICI olarak silinecektir.\n\n"
                "Devam etmek istiyor musunuz?",
                icon='warning'
            )
        else:
            onay = messagebox.askyesno("Silme Onayı", "Seçili kullanıcıyı silmek istediğinize emin misiniz?")

        if onay:
            try:
                Kullanici.sil(kullanici_id)
                messagebox.showinfo("Başarılı", "Kullanıcı ve bağlı tüm veriler başarıyla silindi.")
                self._kullanici_listesini_yukle()
            except Exception as e:
                messagebox.showerror("Güvenlik Kilidi", str(e))

    # ── Kiralamalar ──────────────────────────────────────────────────
    def _tab_kiralamalar(self, parent):
        btn_bar = tk.Frame(parent, bg=BG_MAIN)
        btn_bar.pack(fill="x", padx=16, pady=10)
        make_button(btn_bar, "✓ Kiralamayı Bitir",
                    self._kiralama_bitir, style="outline", width=18).pack(side="left")
        make_button(btn_bar, "🔄 Yenile",
                    self._kiralama_listesini_yukle, style="outline", width=10).pack(side="right")

        cols = ("ID","Kullanıcı","Araç","Başlangıç","Bitiş","Gün","Toplam","Durum")
        frame = tk.Frame(parent, bg=BG_MAIN)
        frame.pack(fill="both", expand=True, padx=16)

        self.kirala_tree = ttk.Treeview(frame, columns=cols, show="headings")
        for col, w in zip(cols, [40,140,150,130,130,50,100,100]):
            self.kirala_tree.heading(col, text=col)
            self.kirala_tree.column(col, width=w)
        sb = ttk.Scrollbar(frame, orient="vertical", command=self.kirala_tree.yview)
        self.kirala_tree.configure(yscrollcommand=sb.set)
        self.kirala_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self._kiralama_listesini_yukle()

    def _kiralama_listesini_yukle(self):
        if not hasattr(self, 'kirala_tree'): return
        for i in self.kirala_tree.get_children():
            self.kirala_tree.delete(i)
        for r in Kiralama.tum_kiralamalar():
            self.kirala_tree.insert("", "end",
                iid=r["kiralama_id"],
                values=(r["kiralama_id"], r["kullanici"], r["arac"],
                        r["baslangic_saat"] or "-",
                        r["bitis_saat"] or "-",
                        r["gun_sayisi"],
                        f"₺{float(r['toplam_fiyat']):,.0f}",
                        r["durum"]))

    def _kiralama_bitir(self):
        sel = self.kirala_tree.selection()
        if not sel:
            messagebox.showwarning("Seçim", "Lütfen bir kiralama seçin.")
            return
        kid = int(sel[0])
        from database import get_connection
        conn = get_connection()
        row  = conn.execute("SELECT arac_id, durum FROM Kiralama WHERE kiralama_id=?",
                            (kid,)).fetchone()
        conn.close()
        if not row:
            return
        if row["durum"].strip().lower() != "aktif":
            messagebox.showinfo("Bilgi", "Bu kiralama zaten tamamlanmış.")
            return
        k = Kiralama(kiralama_id=kid, arac_id=row["arac_id"])
        k.kiralama_bitir()
        messagebox.showinfo("Başarılı", "Kiralama tamamlandı, araç müsait olarak işaretlendi.")
        self._kiralama_listesini_yukle()
        self._arac_listesini_yukle()

    def _cikis(self):
        self.destroy()
        from gui.giris import GirisEkrani
        GirisEkrani().mainloop()