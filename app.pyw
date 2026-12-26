"""Periyodik tablo ezber uygulaması. Açmak için çift tıklayın."""

import sys
import time
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import messagebox, ttk

import languages
import elements as el
from study import (Gecmis, SoruSirasi, ayarlari_oku, ayarlari_yaz, cevabi_kontrol_et,
                     elementleri_sec)
from theme import YAZI_TIPI, Anahtar, Gorunum, SembolKarti, karistir, yavasla

# Exe içinde __file__ her kapanışta silinen geçici klasörü gösterir.
_PROGRAM = sys.executable if getattr(sys, "frozen", False) else __file__
GECMIS_YOLU = Path(_PROGRAM).resolve().parent / "history.json"

DOGRU_BEKLEME_MS = 900
ALANLAR = ("ad", "grup", "periyot", "cesit")


class Uygulama(tk.Tk):
    def __init__(self, gecmis_yolu=GECMIS_YOLU):
        super().__init__()
        self.withdraw()  # Ekran hazır olmadan boş pencere görünmesin
        self.olcek = self.winfo_fpixels("1i") / 96
        genislik = min(self.px(780), self.winfo_screenwidth())
        yukseklik = min(self.px(740), self.winfo_screenheight() - self.px(80))
        self.geometry(f"{genislik}x{yukseklik}")
        self.minsize(min(self.px(780), genislik), min(self.px(700), yukseklik))

        self.ayar_yolu = Path(gecmis_yolu).with_name("settings.json")
        ayarlar = ayarlari_oku(self.ayar_yolu)
        self.karanlik = tk.BooleanVar(value=ayarlar["karanlik"])
        self.dil = tk.StringVar()  # Açılıştaki dil ekranında seçilir
        self.kayitli_dil = ayarlar["dil"]
        self.gorunum = Gorunum(self, self.px)
        self.gorunum.uygula(self.karanlik.get())

        self.gecmis = Gecmis(gecmis_yolu)
        self.ayrintili = tk.BooleanVar(value=False)
        self.ab_sistemi = tk.BooleanVar(value=False)
        self.tumu = tk.BooleanVar(value=False)
        self.ilk_20 = tk.BooleanVar(value=False)
        self.cesit_secimleri = {}
        self.sorulacaklar = {alan: tk.BooleanVar(value=True) for alan in ALANLAR}
        self.zamanlayici = None
        self._hassas = False
        self._kareler = {}  # Süren animasyonların after kimlikleri
        self.sira = None

        self.govde = ttk.Frame(self, padding=(self.px(24), self.px(20)))
        self.govde.place(relwidth=1, relheight=1)
        self.dil_sor()
        self._pencereyi_ac()

    def _pencereyi_ac(self):
        """Pencereyi, içeriği tamamen çizildikten sonra belirerek açar."""
        self._animasyonlari_durdur()
        self.govde.place_configure(y=0)
        self.attributes("-alpha", 0.0)
        self.deiconify()
        self.update()
        self.gorunum.baslik_cubugu(self)
        self._kayarak_gel()
        self.canlandir(380, lambda t: self.attributes("-alpha", yavasla(t)))

    def _bozuk_gecmisi_bildir(self):
        if self.gecmis.yedek:
            dosya, self.gecmis.yedek = self.gecmis.yedek.name, None
            self.mesaj(self.m("gecmis_bozuk"), self.m("gecmis_bozuk_metin", dosya=dosya))

    def m(self, anahtar, **degerler):
        """Seçili dildeki arayüz metni."""
        return languages.metin(self.dil.get(), anahtar, **degerler)

    def terim(self, ad):
        return languages.terim(self.dil.get(), ad)

    def mesaj(self, baslik, metin, onay=None):
        """Uygulamanın dilinde ileti kutusu; onay verilirse sorar ve seçimi döndürür."""
        p = tk.Toplevel(self, bg=self.gorunum.renk["zemin"])
        p.withdraw()
        p.title(baslik)
        p.transient(self)
        p.resizable(False, False)
        sonuc = []

        def kapat(deger):
            sonuc.append(deger)
            p.destroy()
        ttk.Label(p, text=metin, justify="center", wraplength=self.px(420)).pack(
            padx=self.px(28), pady=(self.px(24), self.px(16)))
        satir = ttk.Frame(p)
        satir.pack(pady=(0, self.px(20)))
        if onay:
            ttk.Button(satir, text=onay, command=lambda: kapat(True)).pack(
                side="left", padx=self.px(5))
        kapatan = ttk.Button(satir, text=self.m("vazgec" if onay else "tamam"),
                             style="Ana.TButton", command=lambda: kapat(False))
        kapatan.pack(side="left", padx=self.px(5))
        p.bind("<Return>", lambda _o: p.focus_get() and p.focus_get().invoke())
        p.bind("<Escape>", lambda _o: kapat(False))
        p.protocol("WM_DELETE_WINDOW", lambda: kapat(False))
        p.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() - p.winfo_reqwidth()) // 2
        y = self.winfo_rooty() + (self.winfo_height() - p.winfo_reqheight()) // 3
        p.geometry(f"+{x}+{y}")
        p.deiconify()
        self.gorunum.baslik_cubugu(p)
        p.grab_set()
        kapatan.focus_set()
        self.wait_window(p)
        return bool(sonuc and sonuc[0])

    def px(self, deger):
        return round(deger * self.olcek)

    # ---------- Animasyon ----------

    def canlandir(self, sure, adim, bitti=None):
        """adim(t)'yi sure (ms) boyunca t 0'dan 1'e giderken çağırır."""
        baslangic = time.perf_counter()
        kimlik = object()
        self._hassas_zamanlama(True)

        def kare():
            t = min(1.0, (time.perf_counter() - baslangic) * 1000 / sure)
            adim(t)
            if t < 1:
                self._kareler[kimlik] = self.after(8, kare)
            else:
                self._kareler.pop(kimlik, None)
                if not self._kareler:
                    self._hassas_zamanlama(False)
                if bitti:
                    bitti()
        kare()

    def _hassas_zamanlama(self, acik):
        """Windows zamanlayıcısı normalde 15 ms'de bir çalışır; akıcılık için 1 ms'ye iner."""
        if sys.platform != "win32" or acik == self._hassas:
            return
        import ctypes
        self._hassas = acik
        kutuphane = ctypes.windll.winmm
        (kutuphane.timeBeginPeriod if acik else kutuphane.timeEndPeriod)(1)

    def _animasyonlari_durdur(self):
        for kimlik in self._kareler.values():
            self.after_cancel(kimlik)
        self._kareler.clear()
        self._hassas_zamanlama(False)

    def _kayarak_gel(self):
        """Yeni ekran aşağıdan yerine kayar."""
        mesafe = self.px(40)
        self.canlandir(420, lambda t: self.govde.place_configure(
            y=round(mesafe * (1 - yavasla(t)))))

    def destroy(self):
        self._animasyonlari_durdur()
        super().destroy()

    def _ekrani_temizle(self):
        self._animasyonlari_durdur()
        self.govde.place_configure(y=0)
        self.attributes("-alpha", 1.0)  # Açılış animasyonu yarıda kesildiyse
        self.title(self.m("baslik") if self.dil.get() else "Periyodik Tablo · Periodic Table")
        if self.zamanlayici:
            self.after_cancel(self.zamanlayici)
            self.zamanlayici = None
        self.unbind("<Return>")
        for w in self.govde.winfo_children():
            w.destroy()

    def _kart(self, ust, **yerlesim):
        """Yuvarlak köşeli kart; içeriğin ortalandığı iç çerçeveyi döndürür."""
        kart = ttk.Frame(ust, style="Kart.TFrame", padding=(self.px(16), self.px(12)))
        kart.pack(**yerlesim)
        ic = ttk.Frame(kart, style="Ic.TFrame")
        ic.pack()
        return ic

    # ---------- Dil ----------

    def dil_sor(self):
        """Her açılışta dil seçtirir; son seçilen dil Enter ile onaylanabilir."""
        self._ekrani_temizle()
        orta = ttk.Frame(self.govde)
        orta.place(relx=.5, rely=.42, anchor="center")
        ttk.Label(orta, text="Dilini seç", style="Baslik.TLabel").pack()
        ttk.Label(orta, text="Choose your language", style="Soluk.TLabel",
                  font=(YAZI_TIPI, 14)).pack(pady=(self.px(2), self.px(22)))
        self.dil_dugmeleri = {}
        for dil, ad in languages.DILLER.items():
            d = ttk.Button(orta, text=ad, style="Ana.TButton", width=22,
                           command=lambda dil=dil: self._acilis_dilini_sec(dil))
            d.pack(pady=self.px(6), ipady=self.px(4))
            d.bind("<Return>", lambda _o, d=d: d.invoke())
            self.dil_dugmeleri[dil] = d
        self.dil_dugmeleri[self.kayitli_dil or "tr"].focus_set()
        self._kayarak_gel()

    def _acilis_dilini_sec(self, dil):
        self.dil.set(dil)
        self.baslangic_goster()
        self._ayarlari_kaydet()
        self._bozuk_gecmisi_bildir()

    def _dili_degistir(self):
        self.ayarlar_goster(kaydir=False)
        self._ayarlari_kaydet()

    def _ayarlari_kaydet(self):
        try:
            ayarlari_yaz(self.ayar_yolu, {"karanlik": self.karanlik.get(), "dil": self.dil.get()})
        except OSError as hata:
            self.mesaj(self.m("ayar_kaydedilemedi"), str(hata))

    # ---------- Başlangıç ----------

    def baslangic_goster(self):
        self._ekrani_temizle()
        self.sira = None
        g = self.govde

        ust = ttk.Frame(g)
        ust.pack(fill="x")
        ttk.Button(ust, text="⚙  " + self.m("ayarlar"), command=self.ayarlar_goster).pack(side="left")
        ttk.Button(ust, text=self.m("gecmis"), command=self.gecmis_goster).pack(side="right")
        ttk.Label(g, text=self.m("baslik"), style="Baslik.TLabel").pack(
            pady=(self.px(10), self.px(18)))

        kart = self._kart(g, fill="x", pady=(0, self.px(12)))
        self._secenek(kart, self.m("cesit_ayrintisi"), self.ayrintili,
                      self.m("temel"), self.m("ayrintili"), self._cesitleri_kur)
        self._secenek(kart, self.m("grup_numarasi"), self.ab_sistemi,
                      "1–18", self.m("ab_sistemi"))

        kart = self._kart(g, fill="x", pady=(0, self.px(12)))
        ttk.Label(kart, text=self.m("neler_sorulsun"), style="Kart.Bolum.TLabel").pack(
            pady=(0, self.px(4)))
        satir = ttk.Frame(kart, style="Ic.TFrame")
        satir.pack()
        for alan, degisken in self.sorulacaklar.items():
            ttk.Checkbutton(satir, text=self.m(alan), variable=degisken,
                            command=self._secim_degisti).pack(side="left", padx=self.px(12))

        kart = self._kart(g, fill="x")
        ttk.Label(kart, text=self.m("hangi_elementler"),
                  style="Kart.Bolum.TLabel").pack(pady=(0, self.px(6)))
        genel = ttk.Frame(kart, style="Ic.TFrame")
        genel.pack()
        ttk.Checkbutton(genel, text=self.m("ilk_20"), variable=self.ilk_20,
                        command=self._secim_degisti).pack(side="left", padx=self.px(12))
        ttk.Checkbutton(genel, text=self.m("tumu"), variable=self.tumu,
                        command=self._tumunu_degistir).pack(side="left", padx=self.px(12))
        tk.Frame(kart, height=1, bg=self.gorunum.renk["cizgi"]).pack(fill="x", pady=self.px(8))
        self.cesit_alani = ttk.Frame(kart, style="Ic.TFrame")
        self.cesit_alani.pack()

        self.basla_dugmesi = ttk.Button(g, text=self.m("basla"), style="Ana.TButton",
                                        command=self.calismayi_baslat)
        self.basla_dugmesi.pack(pady=(self.px(18), self.px(6)))
        self.sayi_etiketi = ttk.Label(g, style="Soluk.TLabel")
        self.sayi_etiketi.pack()
        self._cesitleri_kur(koru=True)
        self._kayarak_gel()

    def _secenek(self, ust, baslik, degisken, kapali, acik, komut=None):
        kart = ttk.Frame(ust, style="Ic.TFrame")
        kart.pack(side="left", padx=self.px(8))
        ttk.Label(kart, text=baslik, style="Kart.Bolum.TLabel").pack(pady=(0, self.px(4)))
        satir = ttk.Frame(kart, style="Ic.TFrame")
        satir.pack()
        for metin, deger in ((kapali, False), (acik, True)):
            ttk.Radiobutton(satir, text=metin, variable=degisken, value=deger,
                            command=komut or (lambda: None)).pack(
                side="left", padx=self.px(12))

    def _cesitler(self):
        return el.AYRINTILI_CESITLER if self.ayrintili.get() else el.TEMEL_CESITLER

    def _cesitleri_kur(self, koru=False):
        """Kategori kutularını kurar; koru: önceki işaretler kalsın."""
        for w in self.cesit_alani.winfo_children():
            w.destroy()
        eski = self.cesit_secimleri if koru else {}
        self.cesit_secimleri = {
            c: eski.get(c) or tk.BooleanVar(value=self.tumu.get()) for c in self._cesitler()}
        for i, (cesit, degisken) in enumerate(self.cesit_secimleri.items()):
            sayi = len(elementleri_sec({cesit}, self.ayrintili.get()))
            ttk.Checkbutton(self.cesit_alani, text=f"{self.terim(cesit)} ({sayi})", variable=degisken,
                            command=self._secim_degisti).grid(
                row=i // 2, column=i % 2, sticky="w", padx=self.px(18))
        self._secim_degisti()

    def _tumunu_degistir(self):
        self.ilk_20.set(self.tumu.get())
        for d in self.cesit_secimleri.values():
            d.set(self.tumu.get())
        self._secim_degisti()

    def _secilen_elementler(self):
        secilen = {c for c, d in self.cesit_secimleri.items() if d.get()}
        return elementleri_sec(secilen, self.ayrintili.get(), self.ilk_20.get())

    def _secim_degisti(self):
        self.tumu.set(all(d.get() for d in self.cesit_secimleri.values()))
        sayi = len(self._secilen_elementler())
        soru_var = any(d.get() for d in self.sorulacaklar.values())
        self.basla_dugmesi.state(["!disabled" if sayi and soru_var else "disabled"])
        if not sayi:
            metin = self.m("secim_yok")
        elif not soru_var:
            metin = self.m("soru_yok")
        else:
            metin = self.m("secildi", sayi=sayi)
        self.sayi_etiketi.config(text=metin)

    # ---------- Ayarlar ----------

    def ayarlar_goster(self, kaydir=True):
        self._ekrani_temizle()
        g = self.govde
        ust = ttk.Frame(g)
        ust.pack(fill="x")
        ttk.Button(ust, text="‹  " + self.m("geri"), command=self.baslangic_goster).pack(side="left")
        ttk.Label(g, text=self.m("ayarlar"), style="Baslik.TLabel").pack(
            pady=(self.px(10), self.px(18)))
        kart = self._kart(g, fill="x", pady=(0, self.px(12)))
        ttk.Label(kart, text=self.m("dil"), style="Kart.Bolum.TLabel").pack(pady=(0, self.px(4)))
        satir = ttk.Frame(kart, style="Ic.TFrame")
        satir.pack()
        for dil, ad in languages.DILLER.items():
            ttk.Radiobutton(satir, text=ad, variable=self.dil, value=dil,
                            command=self._dili_degistir).pack(side="left", padx=self.px(12))
        kart = self._kart(g, fill="x")
        etiket = ttk.Label(kart, text=self.m("karanlik"), style="Kart.Bolum.TLabel",
                           cursor="hand2")
        etiket.pack(side="left", padx=(0, self.px(24)))
        self.tema_anahtari = Anahtar(kart, self, self.karanlik, self._temayi_degistir)
        self.tema_anahtari.pack(side="left")
        etiket.bind("<Button-1>", self.tema_anahtari.degistir)
        if kaydir:
            self._kayarak_gel()

    def _temayi_degistir(self):
        self.gorunum.uygula(self.karanlik.get())
        self.ayarlar_goster(kaydir=False)
        self.tema_anahtari.focus_set()
        self._ayarlari_kaydet()

    # ---------- Soru ----------

    def calismayi_baslat(self):
        self.sira = SoruSirasi(self._secilen_elementler())
        self.alanlar = [alan for alan, d in self.sorulacaklar.items() if d.get()]
        self.dogru_sayisi = self.yanlis_sayisi = 0
        self.yeni_soru()
        self._kayarak_gel()

    def yeni_soru(self):
        self.element = self.sira.sonraki()
        self.soru_goster()

    def soru_goster(self):
        self._ekrani_temizle()
        g = self.govde

        ust = ttk.Frame(g)
        ust.pack(fill="x")
        ttk.Button(ust, text=self.m("bitir"), command=self.baslangic_goster).pack(side="left")
        self.yanlis_etiketi = ttk.Label(ust, style="Yanlis.TLabel")
        self.yanlis_etiketi.pack(side="right")
        self.dogru_etiketi = ttk.Label(ust, style="Dogru.TLabel")
        self.dogru_etiketi.pack(side="right", padx=self.px(16))
        self._sayaci_guncelle()

        self.kart = SembolKarti(g, self, self.element.sembol)
        self.kart.pack(pady=(0, self.px(10)))
        self.kart.cevrilerek_gel()

        form = self._kart(g)
        self.ad = tk.StringVar()
        self.grup = tk.StringVar()
        self.periyot = tk.StringVar()
        self.cesit = tk.StringVar()
        self.girdiler = []
        ust_alanlar = [a for a in self.alanlar if a != "cesit"]
        for i, alan in enumerate(ust_alanlar):
            ttk.Label(form, text=self.m("soru_" + alan), style="Kart.Bolum.TLabel").grid(
                row=0, column=i, sticky="w", padx=self.px(8))
            if alan == "ad":
                w = ttk.Entry(form, textvariable=self.ad, width=24, font=(YAZI_TIPI, 11))
            elif alan == "grup":
                gruplar = el.AB_GRUPLAR if self.ab_sistemi.get() else el.IUPAC_GRUPLAR
                self.grup_adlari = {self.terim(x): x for x in gruplar}  # Ekrandaki ad -> grup
                w = ttk.Combobox(form, textvariable=self.grup, width=18,
                                 values=list(self.grup_adlari), height=len(gruplar),
                                 state="readonly", font=(YAZI_TIPI, 11))
            else:
                w = ttk.Combobox(form, textvariable=self.periyot, width=8,
                                 values=[str(p) for p in range(1, 8)],
                                 state="readonly", font=(YAZI_TIPI, 11))
            w.grid(row=1, column=i, padx=self.px(8), pady=self.px(4), sticky="ew")
            self.girdiler.append(w)

        if "cesit" in self.alanlar:
            ttk.Label(form, text=self.m("soru_cesit"), style="Kart.Bolum.TLabel").grid(
                row=2, column=0, columnspan=3, sticky="w", padx=self.px(8),
                pady=(self.px(10) if ust_alanlar else 0, 0))
            cesitler = ttk.Frame(form, style="Ic.TFrame")
            cesitler.grid(row=3, column=0, columnspan=3, sticky="w", padx=self.px(4))
            for i, c in enumerate(self._cesitler()):
                r = ttk.Radiobutton(cesitler, text=self.terim(c), variable=self.cesit, value=c)
                r.grid(row=i // 4, column=i % 4, sticky="w", padx=(0, self.px(12)))
                self.girdiler.append(r)

        self.sonuc_alani = ttk.Frame(g)
        self.sonuc_alani.pack(pady=(self.px(10), 0))
        self.uyari = ttk.Label(self.sonuc_alani, style="Yanlis.TLabel")
        self.uyari.pack()
        for d in (self.ad, self.grup, self.periyot, self.cesit):
            d.trace_add("write", lambda *_: self.uyari.config(text=""))
        dugmeler = ttk.Frame(g)
        dugmeler.pack(pady=self.px(12))
        self.dugme = ttk.Button(dugmeler, text=self.m("cevapla"), style="Ana.TButton",
                                command=self.cevapla)
        self.dugme.pack(side="left")
        self.gec_dugmesi = ttk.Button(dugmeler, text=self.m("gec"), command=self.gec)
        self.gec_dugmesi.pack(side="left", padx=(self.px(10), 0))
        self.bind("<Return>", lambda _o: self.cevapla())
        self.girdiler[0].focus_set()

    def _sayaci_guncelle(self):
        self.dogru_etiketi.config(text=self.m("dogru_sayisi", sayi=self.dogru_sayisi))
        self.yanlis_etiketi.config(text=self.m("yanlis_sayisi", sayi=self.yanlis_sayisi))

    def cevapla(self):
        # Sorulmayan alanlar boş kalır ve sonuca katılmaz.
        grup = self.grup_adlari.get(self.grup.get(), "") if "grup" in self.alanlar else ""
        cevaplar = {"ad": self.ad.get().strip(), "grup": grup,
                    "periyot": self.periyot.get(), "cesit": self.cesit.get()}
        if not any(cevaplar.values()):
            self.uyari.config(text=self.m("bos_cevap"))
            return

        ayarlar = {"ayrintili": self.ayrintili.get(), "ab_sistemi": self.ab_sistemi.get(),
                   "dil": self.dil.get()}
        sonuc = cevabi_kontrol_et(self.element, **cevaplar, **ayarlar)
        self._sonucu_isle(cevaplar, {alan: sonuc[alan] for alan in self.alanlar})

    def gec(self):
        """Bilinmeyen soruyu geçer; yanlış sayılır ve doğru cevaplar gösterilir."""
        self._sonucu_isle(None, None)

    def _sonucu_isle(self, cevaplar, sonuc):
        """Soru geçildiyse cevaplar ve sonuc None'dır."""
        dogru = sonuc is not None and all(sonuc.values())
        if dogru:
            self.dogru_sayisi += 1
        else:
            self.yanlis_sayisi += 1
        self._sayaci_guncelle()

        # Aynı soru ikinci kez cevaplanamasın.
        self.unbind("<Return>")
        for w in self.girdiler:
            w.state(["disabled"])
        self.uyari.destroy()
        self.gec_dugmesi.destroy()
        if dogru:
            self.dugme.state(["disabled"])
            ttk.Label(self.sonuc_alani, text=self.m("dogru_mesaji"), style="Dogru.TLabel",
                      font=(YAZI_TIPI, 16, "bold")).pack()
            self.kart.kutla()
            self.zamanlayici = self.after(DOGRU_BEKLEME_MS, self.yeni_soru)
        else:
            self._dogru_cevaplari_goster(cevaplar, sonuc)
            self.kart.salla()
            self.dugme.config(text=self.m("sonraki"), command=self.yeni_soru)
            # Basılı kalan Enter, cevaplar okunmadan geçmesin.
            self.zamanlayici = self.after(
                500, lambda: self.bind("<Return>", lambda _o: self.yeni_soru()))

        try:
            self.gecmis.ekle(self.element, dogru)
        except OSError as hata:
            self.mesaj(self.m("gecmis_kaydedilemedi"), str(hata))

    def _dogru_cevaplari_goster(self, cevaplar, sonuc):
        e = self.element
        gruplar = e.kabul_edilen_gruplar(self.ab_sistemi.get())
        dogrular = {"ad": e.adi(self.dil.get()),
                    "grup": self.m("veya").join(self.terim(x) for x in gruplar),
                    "periyot": str(e.periyot),
                    "cesit": self.terim(e.cesit(self.ayrintili.get()))}
        self.sonuc_tablosu = t = self._kart(self.sonuc_alani)
        r = self.gorunum.renk
        belirecekler = []  # (etiket, rengi, satırı)

        def yaz(satir, sutun, metin, renk, stil="Kart.Bolum.TLabel"):
            etiket = ttk.Label(t, text=metin, style=stil, foreground=r["kart"])
            etiket.grid(row=satir, column=sutun, sticky="w", padx=self.px(12))
            belirecekler.append((etiket, r[renk], satir))

        if cevaplar:
            yaz(0, 1, self.m("senin_cevabin"), "soluk", "Kart.Soluk.TLabel")
        yaz(0, 2, self.m("dogru_cevap"), "soluk", "Kart.Soluk.TLabel")
        for i, alan in enumerate(self.alanlar, 1):
            yaz(i, 0, self.m(alan), "yazi")
            if cevaplar:
                isaret, renk = ("✓", "yesil") if sonuc[alan] else ("✗", "kirmizi")
                cevap = self.terim(cevaplar[alan]) if alan in ("grup", "cesit") else cevaplar[alan]
                metin = f"{isaret} {cevap[:30]}" if cevap else "-"
                yaz(i, 1, metin, renk)
            yaz(i, 2, dogrular[alan], "yazi")

        def adim(t):  # Satırlar yukarıdan aşağıya sırayla belirir
            for etiket, renk, satir in belirecekler:
                oran = min(1, max(0, t * 2 - satir * .25))
                etiket.config(foreground=karistir(r["kart"], renk, oran))
        self.canlandir(500, adim)

    # ---------- Geçmiş ----------

    def gecmis_goster(self):
        self._ekrani_temizle()
        g = self.govde
        ust = ttk.Frame(g)
        ust.pack(fill="x")
        ttk.Button(ust, text="‹  " + self.m("geri"), command=self.baslangic_goster).pack(side="left")
        temizle = ttk.Button(ust, text=self.m("temizle"), command=self._gecmisi_temizle)
        temizle.pack(side="right")
        if not self.gecmis.kayitlar:
            temizle.state(["disabled"])
        ttk.Label(g, text=self.m("gecmis"), style="Baslik.TLabel").pack(pady=(0, self.px(12)))

        defter = ttk.Notebook(g)
        defter.pack(fill="both", expand=True)
        for baslik, bilinen in (("bildiklerim", True), ("bilemediklerim", False)):
            liste = self.gecmis.liste(bilinen)
            sayfa = ttk.Frame(defter, style="Ic.TFrame", padding=self.px(8))
            defter.add(sayfa, text=f"{self.m(baslik)} ({len(liste)})")
            if liste:
                self._gecmis_tablosu(sayfa, liste)
            else:
                ttk.Label(sayfa, text=self.m("liste_bos"),
                          style="Kart.Soluk.TLabel").pack(pady=self.px(40))
        ttk.Label(g, text=self.m("liste_aciklama"),
                  style="Soluk.TLabel").pack(pady=(self.px(8), 0))
        self._kayarak_gel()

    def _gecmis_tablosu(self, ust, liste):
        sutunlar = [("sembol", 65), ("ad", 115), ("grup", 60), ("periyot", 62),
                    ("cesit", 155), ("dogru", 62), ("yanlis", 58), ("son_cevap", 125)]
        tablo = ttk.Treeview(ust, columns=[s for s, _ in sutunlar], show="headings")
        for ad, genislik in sutunlar:
            tablo.heading(ad, text=self.m(ad), anchor="w")
            tablo.column(ad, width=self.px(genislik), minwidth=self.px(45), anchor="w")
        cubuk = ttk.Scrollbar(ust, command=tablo.yview)
        tablo.configure(yscrollcommand=cubuk.set)
        cubuk.pack(side="right", fill="y")
        tablo.pack(fill="both", expand=True)
        for e, k in liste:
            grup = (self.m("f_blok") if e.grup is None
                    else e.kabul_edilen_gruplar(self.ab_sistemi.get())[0])
            tarih = datetime.fromisoformat(k["tarih"]).strftime(self.m("tarih_bicimi"))
            tablo.insert("", "end", values=(e.sembol, e.adi(self.dil.get()), grup, e.periyot,
                                            self.terim(e.cesit(self.ayrintili.get())),
                                            k["dogru"], k["yanlis"], tarih))

    def _gecmisi_temizle(self):
        if self.mesaj(self.m("temizle"), self.m("temizle_soru"), onay=self.m("temizle_onay")):
            try:
                self.gecmis.temizle()
            except OSError as hata:
                self.mesaj(self.m("gecmis_silinemedi"), str(hata))
            self.gecmis_goster()


def main():
    if sys.platform == "win32":
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)  # Net yazı
        except (AttributeError, OSError):
            pass
    try:
        uygulama = Uygulama()
    except OSError as hata:
        dil = ayarlari_oku(GECMIS_YOLU.with_name("settings.json"))["dil"] or "tr"
        messagebox.showerror(languages.metin(dil, "acilamadi"),
                             languages.metin(dil, "acilamadi_metin", hata=hata))
        return
    uygulama.mainloop()


if __name__ == "__main__":
    main()
