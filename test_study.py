import random
import tempfile
import unittest
from collections import Counter
from pathlib import Path

import languages
import elements as el
from study import (Gecmis, SoruSirasi, ayarlari_oku, ayarlari_yaz, cevabi_kontrol_et,
                     elementleri_sec, sadelestir)

S = el.SEMBOLDEN


class VeriTestleri(unittest.TestCase):
    def test_118_benzersiz_element(self):
        self.assertEqual(len(el.ELEMENTLER), 118)
        self.assertEqual(len(S), 118)
        self.assertEqual(len({e.ad for e in el.ELEMENTLER}), 118)

    def test_adlar_karismaz(self):
        adlar = [a for e in el.ELEMENTLER
                 for a in {sadelestir(x) for x in (e.ad, *e.diger_adlar)}]
        self.assertEqual(len(adlar), len(set(adlar)))

    def test_atom_numaralari(self):
        for sembol, no in dict(Ne=10, Ar=18, Kr=36, Xe=54, W=74, Au=79, Rn=86, U=92, Og=118).items():
            self.assertEqual(S[sembol].no, no)

    def test_ornekler(self):
        beklenen = {
            "H": (1, 1, el.AMETAL, el.AMETAL), "He": (18, 1, el.SOY_GAZ, el.SOY_GAZ),
            "Al": (13, 3, el.DIGER_METAL, el.METAL), "Cl": (17, 3, el.HALOJEN, el.AMETAL),
            "Fe": (8, 4, el.GECIS, el.METAL), "Si": (14, 3, el.YARI_METAL, el.YARI_METAL),
            "La": (None, 6, el.LANTANIT, el.METAL), "Lu": (None, 6, el.LANTANIT, el.METAL),
            "Hf": (4, 6, el.GECIS, el.METAL), "Rf": (4, 7, el.GECIS, el.METAL),
            "Ba": (2, 6, el.TOPRAK_ALKALI, el.METAL), "Og": (18, 7, el.SOY_GAZ, el.SOY_GAZ),
        }
        for s, b in beklenen.items():
            e = S[s]
            self.assertEqual((e.grup, e.periyot, e.ayrintili_cesit, e.temel_cesit), b, s)

    def test_cesit_sayilari(self):
        self.assertEqual(Counter(e.ayrintili_cesit for e in el.ELEMENTLER), {
            el.ALKALI: 6, el.TOPRAK_ALKALI: 6, el.GECIS: 38, el.DIGER_METAL: 12,
            el.YARI_METAL: 6, el.AMETAL: 7, el.HALOJEN: 6, el.SOY_GAZ: 7,
            el.LANTANIT: 15, el.AKTINIT: 15})

    def test_ab_gruplari(self):
        self.assertEqual([el.grubu_abye_cevir(g) for g in range(1, 19)],
                         "1A 2A 3B 4B 5B 6B 7B 8B 8B 8B 1B 2B 3A 4A 5A 6A 7A 8A".split())


class CevapTestleri(unittest.TestCase):
    def kontrol(self, s, ad, grup, periyot, cesit, ayrintili=False, ab=False):
        return cevabi_kontrol_et(S[s], ad, grup, periyot, cesit, ayrintili, ab)

    def test_dogru_ve_yanlis(self):
        self.assertTrue(all(self.kontrol("H", " hidrojen ", "1", "1", el.AMETAL).values()))
        self.assertTrue(all(self.kontrol("Cl", "KLOR", "7A", "3", el.HALOJEN, True, True).values()))
        self.assertEqual(self.kontrol("H", "Helyum", "1", "2", el.AMETAL),
                         {"ad": False, "grup": True, "periyot": False, "cesit": True})

    def test_f_blok_iki_cevabi_da_kabul_eder(self):
        for ab, grup in ((False, "3"), (True, "3B")):
            for cevap in (grup, el.GRUP_YOK):
                self.assertTrue(self.kontrol("La", "Lantan", cevap, "6", el.METAL, ab=ab)["grup"])

    def test_turkce_ad(self):
        for s, ad in [("I", "iyot"), ("I", "İYOT"), ("I", "IYOT"), ("Ag", "gumus"),
                      ("Cu", "BAKIR"), ("Hg", "civa"), ("W", "tungsten"), ("Sc", "Skandyum")]:
            self.assertTrue(self.kontrol(s, ad, "", "", "")["ad"], ad)


class CalismaTestleri(unittest.TestCase):
    def test_filtre(self):
        self.assertEqual(len(elementleri_sec({el.METAL}, False)), 92)
        self.assertEqual(len(elementleri_sec({el.HALOJEN, el.SOY_GAZ}, True)), 13)
        self.assertEqual(len(elementleri_sec(set(el.TEMEL_CESITLER), False)), 118)
        self.assertEqual(len(elementleri_sec(set(el.AYRINTILI_CESITLER), True)), 118)

    def test_ilk_20(self):
        ilk = elementleri_sec(set(), False, ilk_20=True)
        self.assertEqual([e.no for e in ilk], list(range(1, 21)))
        self.assertEqual((ilk[0].sembol, ilk[-1].sembol), ("H", "Ca"))
        # Başka kategoriyle birlikte: ortak elementler (F, Cl) iki kez gelmez.
        self.assertEqual(len(elementleri_sec({el.HALOJEN}, True, ilk_20=True)), 24)

    def test_sira_tekrar_etmez(self):
        for tohum in range(50):
            sira = SoruSirasi(el.ELEMENTLER[:3], random.Random(tohum))
            sorular = [sira.sonraki().sembol for _ in range(30)]
            for i in range(0, 30, 3):
                self.assertEqual(len(set(sorular[i:i + 3])), 3)
            self.assertTrue(all(a != b for a, b in zip(sorular, sorular[1:])))

    def test_tek_element(self):
        sira = SoruSirasi([S["H"]])
        self.assertEqual([sira.sonraki(), sira.sonraki()], [S["H"]] * 2)


class GecmisTestleri(unittest.TestCase):
    def setUp(self):
        self._klasor = tempfile.TemporaryDirectory()
        self.addCleanup(self._klasor.cleanup)
        self.yol = Path(self._klasor.name) / "history.json"

    def test_kaydet_oku_temizle(self):
        g = Gecmis(self.yol)
        g.ekle(S["H"], False)
        g.ekle(S["H"], True)
        g.ekle(S["Fe"], False)
        g = Gecmis(self.yol)
        self.assertEqual([e.sembol for e, _ in g.liste(True)], ["H"])
        self.assertEqual([e.sembol for e, _ in g.liste(False)], ["Fe"])
        self.assertEqual((g.kayitlar["H"]["dogru"], g.kayitlar["H"]["yanlis"]), (1, 1))
        g.temizle()
        self.assertEqual(Gecmis(self.yol).kayitlar, {})

    def test_bozuk_dosya_yedeklenir(self):
        for icerik in ("{bozuk", "[]", '{"H": {}}', '{"Qq": {}}'):
            self.yol.write_text(icerik, encoding="utf-8")
            g = Gecmis(self.yol)
            self.assertEqual(g.kayitlar, {})
            self.assertEqual(g.yedek.read_text(encoding="utf-8"), icerik)


class AyarTestleri(unittest.TestCase):
    def test_kaydet_oku_ve_bozuk_dosya(self):
        with tempfile.TemporaryDirectory() as klasor:
            yol = Path(klasor) / "settings.json"
            bos = {"karanlik": False, "dil": None}
            self.assertEqual(ayarlari_oku(yol), bos)
            ayarlari_yaz(yol, {"karanlik": True, "dil": "en"})
            self.assertEqual(ayarlari_oku(yol), {"karanlik": True, "dil": "en"})
            for icerik in ("{bozuk", "[]", "{}", '{"karanlik": "evet", "dil": "de"}', '{"dil": []}'):
                yol.write_text(icerik, encoding="utf-8")
                self.assertEqual(ayarlari_oku(yol), bos)
            # Dil seçeneği gelmeden önce kaydedilmiş ayar korunur.
            yol.write_text('{"karanlik": true}', encoding="utf-8")
            self.assertEqual(ayarlari_oku(yol), {"karanlik": True, "dil": None})


class DilTestleri(unittest.TestCase):
    def test_metinler_iki_dilde_de_tam(self):
        import re
        tr, en = languages.METINLER["tr"], languages.METINLER["en"]
        self.assertEqual(set(tr), set(en))
        for k in tr:
            self.assertEqual(re.findall(r"{\w+}", tr[k]), re.findall(r"{\w+}", en[k]), k)

    def test_terimler(self):
        for liste in (el.AYRINTILI_CESITLER, el.TEMEL_CESITLER, el.AB_GRUPLAR, el.IUPAC_GRUPLAR):
            self.assertEqual(len({languages.terim("en", x) for x in liste}), len(liste))
        self.assertEqual(languages.terim("en", el.SOY_GAZ), "Noble gas")
        self.assertEqual(languages.terim("tr", el.SOY_GAZ), "Soy gaz")

    def test_ingilizce_adlar(self):
        self.assertEqual(len({e.ad_en for e in el.ELEMENTLER}), 118)
        beklenen = dict(H="Hydrogen", Na="Sodium", Fe="Iron", Ag="Silver", Sn="Tin", Sb="Antimony",
                        I="Iodine", Ho="Holmium", Lu="Lutetium", W="Tungsten", Au="Gold",
                        Hg="Mercury", Pb="Lead", Rn="Radon", U="Uranium", Lr="Lawrencium",
                        Cn="Copernicium", Og="Oganesson")
        for s, ad in beklenen.items():
            self.assertEqual(S[s].ad_en, ad)

    def test_cevap_secilen_dilde_beklenir(self):
        def ad(s, cevap, dil):
            return cevabi_kontrol_et(S[s], cevap, "", "", "", False, False, dil)["ad"]
        self.assertTrue(ad("Fe", "IRON", "en"))
        self.assertTrue(ad("Al", "aluminium", "en"))
        self.assertFalse(ad("Fe", "Demir", "en"))
        self.assertFalse(ad("Fe", "Iron", "tr"))


if __name__ == "__main__":
    unittest.main()
