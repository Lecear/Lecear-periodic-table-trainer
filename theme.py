"""Açık/karanlık temalar ve özel çizimler: sembol kartı, aç-kapa anahtarı."""

import math
import random
import sys
import tkinter as tk
from tkinter import ttk

YAZI_TIPI = "Segoe UI"

ACIK = {
    "zemin": "#eef2fa", "kart": "#ffffff", "girdi": "#ffffff", "yazi": "#1d2738",
    "soluk": "#5b6779", "cizgi": "#ccd5e5", "uzeri": "#dfe7f7",
    "vurgu": "#2f5fd8", "vurgu_uzeri": "#244db5", "vurgu_yazi": "#2f5fd8",
    "yesil": "#17713a", "kirmizi": "#b3261e",
}
KARANLIK = {
    "zemin": "#12161f", "kart": "#1c2330", "girdi": "#262f40", "yazi": "#e8ecf4",
    "soluk": "#9fabbe", "cizgi": "#3a465b", "uzeri": "#2c374b",
    "vurgu": "#3f6fe0", "vurgu_uzeri": "#5581ea", "vurgu_yazi": "#8fb0ff",
    "yesil": "#63d28e", "kirmizi": "#ff8f86",
}
KONFETI_RENKLERI = ("#2f9e5b", "#f2b134", "#4f83f1", "#e8618c", "#9b6bdf")


def karistir(renk1, renk2, t):
    """renk1'den renk2'ye t (0-1) oranında geçiş rengi."""
    a, b = (tuple(int(r[i:i + 2], 16) for i in (1, 3, 5)) for r in (renk1, renk2))
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def yavasla(t):
    """Hızlı başlayıp yumuşak duran hareket eğrisi."""
    return 1 - (1 - t) ** 3


def svg(pencere, en, boy, icerik):
    return tk.PhotoImage(master=pencere, format="svg", data=(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{en}" height="{boy}">{icerik}</svg>'))


def svg_kutu(en, boy, yaricap, dolgu, cizgi, kalinlik):
    k = kalinlik / 2
    return (f'<rect x="{k}" y="{k}" width="{en - kalinlik}" height="{boy - kalinlik}" '
            f'rx="{yaricap}" fill="{dolgu}" stroke="{cizgi}" stroke-width="{kalinlik}"/>')


class Gorunum:
    """İki ttk temasını kurar ve aralarında geçiş yapar."""

    def __init__(self, pencere, px):
        self.pencere, self.px = pencere, px
        self.renk = ACIK
        self._resimler = []  # Tk, tutulmayan resimleri siler
        try:
            svg(pencere, 4, 4, "")
            self.svg_var = True
        except tk.TclError:  # Tk 9'dan eski: düz köşeli görünüm
            self.svg_var = False
        self.stil = ttk.Style(pencere)
        for ad, renk in (("acik", ACIK), ("karanlik", KARANLIK)):
            self.stil.theme_create(ad, parent="clam")
            self.stil.theme_use(ad)
            self._renkleri_kur(renk)
            if self.svg_var:
                self._sekilleri_kur(renk)

    def uygula(self, karanlik):
        self.renk = r = KARANLIK if karanlik else ACIK
        self.stil.theme_use("karanlik" if karanlik else "acik")
        self.pencere.configure(bg=r["zemin"])
        liste = "*TCombobox*Listbox."
        for secenek, deger in (("background", r["girdi"]), ("foreground", r["yazi"]),
                               ("selectBackground", r["vurgu"]), ("selectForeground", "#ffffff"),
                               ("font", (YAZI_TIPI, 11))):
            self.pencere.option_add(liste + secenek, deger)
        self.baslik_cubugu(self.pencere)

    def baslik_cubugu(self, pencere):
        """Pencere başlığını temaya uydurur."""
        if sys.platform != "win32":
            return
        import ctypes
        try:
            pencere.update_idletasks()
            kimlik = ctypes.windll.user32.GetParent(pencere.winfo_id())
            deger = ctypes.c_int(int(self.renk is KARANLIK))
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                ctypes.c_void_p(kimlik), 20, ctypes.byref(deger), 4)
        except (AttributeError, OSError):
            pass

    def _renkleri_kur(self, r):
        s, px = self.stil, self.px
        kalin = (YAZI_TIPI, 11, "bold")
        s.configure(".", background=r["zemin"], foreground=r["yazi"], font=(YAZI_TIPI, 11),
                    bordercolor=r["cizgi"], lightcolor=r["cizgi"], darkcolor=r["cizgi"],
                    troughcolor=r["zemin"], fieldbackground=r["girdi"], insertcolor=r["yazi"],
                    selectbackground=r["vurgu"], selectforeground="#ffffff",
                    focuscolor=r["vurgu_yazi"], arrowcolor=r["yazi"])

        s.configure("Kart.TFrame", background=r["zemin"] if self.svg_var else r["kart"])
        s.configure("Ic.TFrame", background=r["kart"])

        s.configure("Baslik.TLabel", font=(YAZI_TIPI, 24, "bold"))
        s.configure("Bolum.TLabel", font=kalin)
        s.configure("Soluk.TLabel", foreground=r["soluk"])
        s.configure("Dogru.TLabel", foreground=r["yesil"], font=kalin)
        s.configure("Yanlis.TLabel", foreground=r["kirmizi"], font=kalin)
        for ad in ("TLabel", "Bolum.TLabel", "Soluk.TLabel", "Dogru.TLabel", "Yanlis.TLabel"):
            s.configure("Kart." + ad, background=r["kart"])

        dugme_zemini = r["zemin"] if self.svg_var else r["kart"]
        ana_zemini = r["zemin"] if self.svg_var else r["vurgu"]
        s.configure("TButton", padding=(px(16), px(8)), background=dugme_zemini, anchor="center")
        s.map("TButton", foreground=[("disabled", r["soluk"])])
        s.configure("Ana.TButton", background=ana_zemini, foreground="#ffffff", font=kalin)
        s.map("Ana.TButton", foreground=[("disabled", r["soluk"])])
        if not self.svg_var:
            s.map("TButton", background=[("active", r["uzeri"])])
            s.map("Ana.TButton", background=[("disabled", r["cizgi"]),
                                             ("active", r["vurgu_uzeri"])])

        for tur in ("TRadiobutton", "TCheckbutton"):
            s.configure(tur, padding=px(3), indicatorsize=px(14), background=r["kart"],
                        indicatorbackground=r["girdi"], indicatorforeground=r["vurgu_yazi"])
            s.map(tur, foreground=[("disabled", r["soluk"]), ("active", r["vurgu_yazi"])])

        s.configure("TEntry", padding=px(7), background=r["kart"])
        s.map("TEntry", foreground=[("disabled", r["soluk"])])
        s.configure("TCombobox", padding=px(7), background=r["kart"], arrowsize=px(14))
        s.map("TCombobox", foreground=[("disabled", r["soluk"])],
              fieldbackground=[("readonly", r["girdi"])],
              selectbackground=[("readonly", r["girdi"])],
              selectforeground=[("disabled", r["soluk"]), ("readonly", r["yazi"])])

        s.configure("Treeview", rowheight=px(30), background=r["kart"],
                    fieldbackground=r["kart"], borderwidth=0)
        s.map("Treeview", background=[("selected", r["vurgu"])],
              foreground=[("selected", "#ffffff")])
        s.configure("Treeview.Heading", font=(YAZI_TIPI, 10, "bold"), padding=px(6),
                    background=r["uzeri"], relief="flat")
        s.configure("TNotebook", tabmargins=0, borderwidth=0)
        s.configure("TNotebook.Tab", padding=(px(16), px(8)), background=r["zemin"],
                    foreground=r["soluk"])
        s.map("TNotebook.Tab", background=[("selected", r["kart"]), ("active", r["uzeri"])],
              foreground=[("selected", r["vurgu_yazi"])],
              lightcolor=[("selected", r["kart"])])
        s.configure("TScrollbar", background=r["cizgi"], troughcolor=r["kart"],
                    bordercolor=r["kart"], lightcolor=r["cizgi"], darkcolor=r["cizgi"],
                    arrowcolor=r["yazi"])
        s.map("TScrollbar", background=[("disabled", r["kart"]), ("active", r["soluk"])])

    def _sekilleri_kur(self, r):
        """Yuvarlak köşeli kart, düğme, giriş kutusu ve işaret kutuları."""
        s, px = self.stil, self.px
        ince, kalin = max(1, px(1)), px(2)

        # ttk, resmin ortasını döşeyerek alanı doldurur. Resim küçük olursa binlerce
        # parça çizilir ve pencere saniyelerce geç açılır; bu yüzden resimler büyük.
        def kutu(dolgu, cizgi, kalinlik=ince, yaricap=px(9), en=px(300), boy=px(60)):
            return self._sakla(svg(self.pencere, en, boy,
                                   svg_kutu(en, boy, yaricap, dolgu, cizgi, kalinlik)))

        def isaret(sekil, dolgu, cizgi, ic=""):
            # Sağdaki boşluk, işaret ile yazıyı ayırır.
            b = px(18)
            yaricap = b / 2 if sekil == "daire" else px(5)
            return self._sakla(svg(self.pencere, b + px(8), b,
                                   svg_kutu(b, b, yaricap, dolgu, cizgi, max(1, px(1.5))) + ic))

        def resim_ogesi(ad, varsayilan, *durumlar, **secenekler):
            s.element_create(ad, "image", varsayilan, *durumlar, **secenekler)

        # width/height: öğenin en küçük boyutu (verilmezse resmin boyutu olur)
        kenar = {"border": px(11), "padding": 0, "sticky": "nswe",
                 "width": px(24), "height": px(24)}
        resim_ogesi("Kart.zemin", kutu(r["kart"], r["cizgi"], yaricap=px(12), en=px(800), boy=px(400)),
                    border=px(13), sticky="nswe", width=px(28), height=px(28))
        s.layout("Kart.TFrame", [("Kart.zemin", {"sticky": "nswe"})])

        resim_ogesi("Dugme.zemin", kutu(r["kart"], r["cizgi"]),
                    ("disabled", kutu(r["zemin"], r["cizgi"])),
                    ("pressed", kutu(r["cizgi"], r["cizgi"])),
                    ("active", kutu(r["uzeri"], r["vurgu"])),
                    ("focus", kutu(r["kart"], r["vurgu_yazi"], kalin)), **kenar)
        resim_ogesi("Ana.zemin", kutu(r["vurgu"], r["vurgu"]),
                    ("disabled", kutu(r["cizgi"], r["cizgi"])),
                    ("pressed", kutu(r["vurgu"], r["yazi"])),
                    ("active", kutu(r["vurgu_uzeri"], r["vurgu_uzeri"])),
                    ("focus", kutu(r["vurgu"], r["yazi"], kalin)), **kenar)
        for stil, oge in (("TButton", "Dugme.zemin"), ("Ana.TButton", "Ana.zemin")):
            s.layout(stil, [(oge, {"sticky": "nswe", "children": [
                ("Button.padding", {"sticky": "nswe", "children": [
                    ("Button.label", {"sticky": "nswe"})]})]})])

        resim_ogesi("Girdi.zemin", kutu(r["girdi"], r["cizgi"]),
                    ("disabled", kutu(r["kart"], r["cizgi"])),
                    ("focus", kutu(r["girdi"], r["vurgu_yazi"], kalin)),
                    ("active", kutu(r["girdi"], r["soluk"])), **kenar)
        ok = px(12)
        resim_ogesi("Girdi.ok", self._sakla(svg(
            self.pencere, ok * 2, ok,
            f'<path d="M{ok * .2} {ok * .3} L{ok * .6} {ok * .7} L{ok} {ok * .3}" fill="none" '
            f'stroke="{r["soluk"]}" stroke-width="{px(2)}" stroke-linecap="round"/>')), sticky="")
        s.layout("TEntry", [("Girdi.zemin", {"sticky": "nswe", "children": [
            ("Entry.padding", {"sticky": "nswe", "children": [
                ("Entry.textarea", {"sticky": "nswe"})]})]})])
        s.layout("TCombobox", [("Girdi.zemin", {"sticky": "nswe", "children": [
            ("Girdi.ok", {"side": "right", "sticky": ""}),
            ("Combobox.padding", {"sticky": "nswe", "expand": True, "children": [
                ("Combobox.textarea", {"sticky": "nswe"})]})]})])

        b = px(18)
        tik = (f'<path d="M{b * .27} {b * .52} L{b * .44} {b * .69} L{b * .74} {b * .34}" '
               f'fill="none" stroke="#ffffff" stroke-width="{px(2)}" stroke-linecap="round" '
               f'stroke-linejoin="round"/>')
        nokta = f'<circle cx="{b / 2}" cy="{b / 2}" r="{b * .2}" fill="#ffffff"/>'
        for stil, oge, sekil, ic in (("TCheckbutton", "Kutu.isaret", "kare", tik),
                                     ("TRadiobutton", "Radyo.isaret", "daire", nokta)):
            resim_ogesi(oge, isaret(sekil, r["girdi"], r["soluk"]),
                        ("selected", "disabled", isaret(sekil, r["soluk"], r["soluk"], ic)),
                        ("disabled", isaret(sekil, r["kart"], r["cizgi"])),
                        ("selected", isaret(sekil, r["vurgu"], r["vurgu"], ic)),
                        ("active", isaret(sekil, r["uzeri"], r["vurgu_yazi"])), sticky="")
            tur = stil[1:]
            s.layout(stil, [(f"{tur}.padding", {"sticky": "nswe", "children": [
                (oge, {"side": "left", "sticky": ""}),
                (f"{tur}.focus", {"side": "left", "sticky": "w", "children": [
                    (f"{tur}.label", {"sticky": "nswe"})]})]})])

    def _sakla(self, resim):
        self._resimler.append(resim)
        return resim


class SembolKarti(tk.Canvas):
    """Element sembolünü gösteren kart. Animasyonlar uygulamanın canlandir'ı ile çalışır."""

    def __init__(self, ust, uygulama, sembol):
        g = uygulama.gorunum
        self.uyg, self.px, self.r, self.svg_var = uygulama, g.px, g.renk, g.svg_var
        self.sembol = sembol
        self.en, self.boy = self.px(560), self.px(158)
        super().__init__(ust, width=self.en, height=self.boy, bg=self.r["zemin"],
                         highlightthickness=0)
        self.ciz()

    def ciz(self, oran=1.0, kayma=0, cerceve=None):
        """oran: kartın açılma miktarı (0-1), kayma: yatay kayma (piksel)."""
        self.delete("kart")
        x, y = self.en / 2 + kayma, self.boy / 2
        boy = self.px(140)
        en = max(self.px(10), round(boy * oran))
        cerceve = cerceve or self.r["vurgu"]
        if self.svg_var:
            self._resim = svg(self, en, boy, svg_kutu(
                en, boy, min(self.px(18), en / 2), self.r["kart"], cerceve, self.px(3)))
            self.create_image(x, y, image=self._resim, tags="kart")
        else:
            self.create_rectangle(x - en / 2, y - boy / 2, x + en / 2, y + boy / 2, tags="kart",
                                  fill=self.r["kart"], outline=cerceve, width=self.px(3))
        punto = round(self.px(68) * oran)
        if punto > 4:
            self.create_text(x, y, text=self.sembol, fill=self.r["yazi"], tags="kart",
                             font=(YAZI_TIPI, -punto, "bold"))

    def cevrilerek_gel(self):
        self.uyg.canlandir(320, lambda t: self.ciz(oran=yavasla(t)))

    def salla(self):
        """Yanlış cevap: kart kırmızı olur ve sağa sola sallanır."""
        genlik = self.px(16)
        self.uyg.canlandir(450, lambda t: self.ciz(
            kayma=genlik * (1 - t) * math.sin(t * math.pi * 6), cerceve=self.r["kirmizi"]))

    def kutla(self):
        """Doğru cevap: kart yeşil olur ve konfeti saçılır."""
        parcalar = []
        for _ in range(36):
            aci = random.uniform(0, 2 * math.pi)
            parcalar.append((math.cos(aci) * random.uniform(.5, 1), math.sin(aci),
                             self.px(random.uniform(3, 6)), random.choice(KONFETI_RENKLERI)))

        def adim(t):
            self.ciz(cerceve=karistir(self.r["vurgu"], self.r["yesil"], min(1, t * 4)))
            self.delete("konfeti")
            uzaklik = yavasla(t)
            for dx, dy, cap, renk in parcalar:
                x = self.en / 2 + dx * self.en * .48 * uzaklik
                y = self.boy / 2 + dy * self.boy * .4 * uzaklik + self.boy * .25 * t * t
                self.create_oval(x - cap, y - cap, x + cap, y + cap, outline="", tags="konfeti",
                                 fill=karistir(renk, self.r["zemin"], t ** 3))
            self.tag_raise("kart")
        self.uyg.canlandir(800, adim)


class Anahtar(tk.Canvas):
    """Kayan aç-kapa anahtarı; fare, boşluk ve Enter ile çalışır."""

    def __init__(self, ust, uygulama, degisken, komut):
        g = uygulama.gorunum
        self.uyg, self.px, self.r, self.svg_var = uygulama, g.px, g.renk, g.svg_var
        self.degisken, self.komut = degisken, komut
        self.hareketli = False
        self.en, self.boy = self.px(54), self.px(30)
        super().__init__(ust, width=self.en, height=self.boy, bg=self.r["kart"], takefocus=1,
                         cursor="hand2", highlightthickness=self.px(2),
                         highlightbackground=self.r["kart"], highlightcolor=self.r["vurgu_yazi"])
        for olay in ("<Button-1>", "<space>", "<Return>"):
            self.bind(olay, self.degistir)
        self.ciz(float(degisken.get()))

    def ciz(self, konum):
        self.delete("all")
        k = self.px(2)  # Odak çerçevesinin payı
        renk = karistir(self.r["soluk"], self.r["vurgu"], konum)
        cap = self.boy / 2 - self.px(4)
        x = self.boy / 2 + konum * (self.en - self.boy)
        if self.svg_var:
            self._resim = svg(self, self.en, self.boy,
                              f'<rect width="{self.en}" height="{self.boy}" rx="{self.boy / 2}" '
                              f'fill="{renk}"/><circle cx="{x}" cy="{self.boy / 2}" r="{cap}" '
                              f'fill="#ffffff"/>')
            self.create_image(k, k, image=self._resim, anchor="nw")
        else:
            self.create_rectangle(k, k, k + self.en, k + self.boy, fill=renk, outline="")
            self.create_oval(k + x - cap, k + self.boy / 2 - cap, k + x + cap,
                             k + self.boy / 2 + cap, fill="#ffffff", outline="")

    def degistir(self, _olay=None):
        if self.hareketli:
            return
        self.hareketli = True
        yeni = not self.degisken.get()
        self.degisken.set(yeni)
        self.uyg.canlandir(180, lambda t: self.ciz(yavasla(t) if yeni else 1 - yavasla(t)),
                           self._bitti)

    def _bitti(self):
        self.hareketli = False
        self.komut()
