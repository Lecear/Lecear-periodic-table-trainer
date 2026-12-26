"""Arayüzden bağımsız çalışma mantığı: soru sırası, cevap kontrolü, geçmiş."""

import json
import os
import random
import unicodedata
from datetime import datetime
from pathlib import Path

from elements import ELEMENTLER, SEMBOLDEN


def sadelestir(metin):
    """Büyük/küçük harf, Türkçe karakter ve -iyum/-yum farklarını yok sayar."""
    metin = metin.replace("İ", "i").replace("I", "i").lower().replace("ı", "i")
    metin = unicodedata.normalize("NFKD", metin)
    metin = "".join(h for h in metin if h.isalnum())
    return metin.replace("iyum", "yum")


def elementleri_sec(cesitler, ayrintili, ilk_20=False):
    """Seçilen çeşitlerin elementleri; ilk_20 ise ilk 20 element de eklenir."""
    return [e for e in ELEMENTLER
            if e.cesit(ayrintili) in cesitler or (ilk_20 and e.no <= 20)]


def cevabi_kontrol_et(element, ad, grup, periyot, cesit, ayrintili, ab_sistemi, dil="tr"):
    """Her alan için cevabın doğru olup olmadığını döndürür."""
    adlar = {sadelestir(a) for a in element.kabul_edilen_adlar(dil)}
    return {
        "ad": sadelestir(ad) in adlar,
        "grup": grup in element.kabul_edilen_gruplar(ab_sistemi),
        "periyot": periyot == str(element.periyot),
        "cesit": cesit == element.cesit(ayrintili),
    }


def ayarlari_oku(yol):
    """Eksik veya hatalı ayarların yerine varsayılanı koyar; dil None ise seçilmemiştir."""
    try:
        veri = json.loads(Path(yol).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        veri = None
    if not isinstance(veri, dict):
        veri = {}
    dil = veri.get("dil")
    return {"karanlik": veri.get("karanlik") is True, "dil": dil if dil in ("tr", "en") else None}


def ayarlari_yaz(yol, ayarlar):
    Path(yol).write_text(json.dumps(ayarlar), encoding="utf-8")


class SoruSirasi:
    """Elementleri karıştırıp birer kez verir; bitince yeniden karıştırır."""

    def __init__(self, elementler, rastgele=None):
        if not elementler:
            raise ValueError("En az bir element gerekli")
        self._elementler = list(elementler)
        self._rastgele = rastgele or random.Random()
        self._kalan = []
        self._son = None

    def sonraki(self):
        if not self._kalan:
            self._kalan = self._elementler[:]
            self._rastgele.shuffle(self._kalan)
            # Yeni turun ilk sorusu, önceki turun son sorusu olmasın.
            if len(self._kalan) > 1 and self._kalan[-1] == self._son:
                self._kalan[0], self._kalan[-1] = self._kalan[-1], self._kalan[0]
        self._son = self._kalan.pop()
        return self._son


class Gecmis:
    """Element başına doğru/yanlış sayısını ve son cevabı dosyada tutar."""

    def __init__(self, yol):
        self.yol = Path(yol)
        self.yedek = None  # Bozuk dosya bulunduysa yedeğinin yolu
        self.kayitlar = {}
        try:
            self.kayitlar = self._dogrula(json.loads(self.yol.read_text(encoding="utf-8")))
        except FileNotFoundError:
            pass
        except ValueError:
            damga = datetime.now().strftime("%Y%m%d-%H%M%S")
            self.yedek = self.yol.with_name(f"{self.yol.stem}.corrupt-{damga}.json")
            os.replace(self.yol, self.yedek)

    @staticmethod
    def _dogrula(veri):
        if not isinstance(veri, dict):
            raise ValueError("Geçmiş biçimi hatalı")
        for sembol, k in veri.items():
            if not (sembol in SEMBOLDEN and isinstance(k, dict)
                    and type(k.get("dogru")) is int and type(k.get("yanlis")) is int
                    and isinstance(k.get("son_dogru"), bool)
                    and isinstance(k.get("tarih"), str)):
                raise ValueError("Geçmiş kaydı hatalı")
            datetime.fromisoformat(k["tarih"])
        return veri

    def ekle(self, element, dogru):
        k = self.kayitlar.setdefault(element.sembol, {"dogru": 0, "yanlis": 0})
        k["dogru" if dogru else "yanlis"] += 1
        k["son_dogru"] = dogru
        k["tarih"] = datetime.now().isoformat(timespec="seconds")
        self._kaydet()

    def liste(self, bilinen):
        """Son cevabı doğru (veya yanlış) olanlar, en yeni önce."""
        secilen = [(SEMBOLDEN[s], k) for s, k in self.kayitlar.items()
                   if k["son_dogru"] == bilinen]
        return sorted(secilen, key=lambda c: c[1]["tarih"], reverse=True)

    def temizle(self):
        self.kayitlar = {}
        self._kaydet()

    def _kaydet(self):
        gecici = self.yol.with_suffix(".tmp")
        gecici.write_text(json.dumps(self.kayitlar, ensure_ascii=False, indent=2),
                          encoding="utf-8")
        os.replace(gecici, self.yol)
