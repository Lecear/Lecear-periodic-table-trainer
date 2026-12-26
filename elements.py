"""Periyodik tablodaki 118 elementin verisi."""

from dataclasses import dataclass

ALKALI = "Alkali metal"
TOPRAK_ALKALI = "Toprak alkali metal"
GECIS = "Geçiş metali"
DIGER_METAL = "Diğer metal"
YARI_METAL = "Yarı metal"
AMETAL = "Ametal"
HALOJEN = "Halojen"
SOY_GAZ = "Soy gaz"
LANTANIT = "Lantanit"
AKTINIT = "Aktinit"
METAL = "Metal"

AYRINTILI_CESITLER = [
    ALKALI, TOPRAK_ALKALI, GECIS, DIGER_METAL, YARI_METAL,
    AMETAL, HALOJEN, SOY_GAZ, LANTANIT, AKTINIT,
]
TEMEL_CESITLER = [METAL, AMETAL, YARI_METAL, SOY_GAZ]

GRUP_YOK = "Grup yok (f-blok)"
IUPAC_GRUPLAR = [str(g) for g in range(1, 19)] + [GRUP_YOK]
AB_GRUPLAR = [f"{n}A" for n in range(1, 9)] + [f"{n}B" for n in range(1, 9)] + [GRUP_YOK]


@dataclass(frozen=True)
class Element:
    no: int
    sembol: str
    ad: str
    grup: int | None  # 1-18; lantanit ve aktinitlerde None
    periyot: int
    ayrintili_cesit: str
    diger_adlar: tuple[str, ...] = ()
    ad_en: str = ""
    diger_adlar_en: tuple[str, ...] = ()

    def adi(self, dil):
        return self.ad_en if dil == "en" else self.ad

    def kabul_edilen_adlar(self, dil):
        if dil == "en":
            return (self.ad_en, *self.diger_adlar_en)
        return (self.ad, *self.diger_adlar)

    @property
    def temel_cesit(self):
        if self.ayrintili_cesit in (AMETAL, HALOJEN):
            return AMETAL
        if self.ayrintili_cesit in (YARI_METAL, SOY_GAZ):
            return self.ayrintili_cesit
        return METAL

    def cesit(self, ayrintili):
        return self.ayrintili_cesit if ayrintili else self.temel_cesit

    def kabul_edilen_gruplar(self, ab_sistemi):
        """Doğru sayılan grup cevapları; ilki ekranda gösterilen cevaptır."""
        if self.grup is None:
            return (GRUP_YOK, "3B" if ab_sistemi else "3")
        return (grubu_abye_cevir(self.grup) if ab_sistemi else str(self.grup),)


def grubu_abye_cevir(grup):
    if grup <= 2:
        return f"{grup}A"
    if grup <= 7:
        return f"{grup}B"
    if grup <= 10:
        return "8B"
    if grup <= 12:
        return f"{grup - 10}B"
    return f"{grup - 10}A"


# Atom numarası sırasıyla "sembol ad"; her satır bir periyottur.
_PERIYOTLAR = [
    "H Hidrojen,He Helyum",
    "Li Lityum,Be Berilyum,B Bor,C Karbon,N Azot,O Oksijen,F Flor,Ne Neon",
    "Na Sodyum,Mg Magnezyum,Al Alüminyum,Si Silisyum,P Fosfor,S Kükürt,Cl Klor,Ar Argon",
    "K Potasyum,Ca Kalsiyum,Sc Skandiyum,Ti Titanyum,V Vanadyum,Cr Krom,Mn Mangan,Fe Demir,"
    "Co Kobalt,Ni Nikel,Cu Bakır,Zn Çinko,Ga Galyum,Ge Germanyum,As Arsenik,Se Selenyum,"
    "Br Brom,Kr Kripton",
    "Rb Rubidyum,Sr Stronsiyum,Y İtriyum,Zr Zirkonyum,Nb Niyobyum,Mo Molibden,Tc Teknesyum,"
    "Ru Rutenyum,Rh Rodyum,Pd Paladyum,Ag Gümüş,Cd Kadmiyum,In İndiyum,Sn Kalay,Sb Antimon,"
    "Te Tellür,I İyot,Xe Ksenon",
    "Cs Sezyum,Ba Baryum,La Lantan,Ce Seryum,Pr Praseodim,Nd Neodim,Pm Prometyum,"
    "Sm Samaryum,Eu Evropiyum,Gd Gadolinyum,Tb Terbiyum,Dy Disprozyum,Ho Holmiyum,"
    "Er Erbiyum,Tm Tulyum,Yb İterbiyum,Lu Lutesyum,Hf Hafniyum,Ta Tantal,W Volfram,"
    "Re Renyum,Os Osmiyum,Ir İridyum,Pt Platin,Au Altın,Hg Cıva,Tl Talyum,Pb Kurşun,"
    "Bi Bizmut,Po Polonyum,At Astatin,Rn Radon",
    "Fr Fransiyum,Ra Radyum,Ac Aktinyum,Th Toryum,Pa Protaktinyum,U Uranyum,Np Neptünyum,"
    "Pu Plütonyum,Am Amerikyum,Cm Küriyum,Bk Berkelyum,Cf Kaliforniyum,Es Aynştaynyum,"
    "Fm Fermiyum,Md Mendelevyum,No Nobelyum,Lr Lavrensiyum,Rf Rutherfordiyum,Db Dubniyum,"
    "Sg Seaborgiyum,Bh Bohriyum,Hs Hassiyum,Mt Meitneriyum,Ds Darmstadtiyum,Rg Röntgenyum,"
    "Cn Kopernikyum,Nh Nihonyum,Fl Flerovyum,Mc Moskovyum,Lv Livermoryum,Ts Tennesin,"
    "Og Oganesson",
]

_DIGER_ADLAR = {
    "N": ("Nitrojen",),
    "Si": ("Silikon", "Silisium"),
    "S": ("Sülfür",),
    "Mn": ("Manganez",),
    "Mo": ("Molibdenyum",),
    "Te": ("Telluryum",),
    "I": ("İyodin",),
    "Xe": ("Zenon",),
    "La": ("Lantanyum",),
    "Pr": ("Praseodimyum", "Praseodmiyum"),
    "Nd": ("Neodimyum", "Neodmiyum"),
    "Eu": ("Avrupyum", "Europyum", "Öropyum"),
    "Lu": ("Lütesyum",),
    "Ta": ("Tantalyum",),
    "W": ("Tungsten", "Wolfram"),
    "Pt": ("Platinyum",),
    "At": ("Astat",),
    "Es": ("Einsteinyum", "Aynştanyum"),
    "Lr": ("Lawrensiyum", "Lorensiyum"),
    "Rf": ("Radefordiyum",),
    "Sg": ("Siborgiyum",),
    "Mt": ("Maytneriyum",),
    "Rg": ("Roentgenyum",),
    "Cn": ("Kopernisyum",),
    "Ts": ("Tennessin",),
    "Og": ("Oganeson",),
}

# Atom numarası sırasıyla İngilizce adlar.
_ADLAR_EN = """
Hydrogen Helium Lithium Beryllium Boron Carbon Nitrogen Oxygen Fluorine Neon
Sodium Magnesium Aluminum Silicon Phosphorus Sulfur Chlorine Argon Potassium Calcium
Scandium Titanium Vanadium Chromium Manganese Iron Cobalt Nickel Copper Zinc
Gallium Germanium Arsenic Selenium Bromine Krypton Rubidium Strontium Yttrium Zirconium
Niobium Molybdenum Technetium Ruthenium Rhodium Palladium Silver Cadmium Indium Tin
Antimony Tellurium Iodine Xenon Cesium Barium Lanthanum Cerium Praseodymium Neodymium
Promethium Samarium Europium Gadolinium Terbium Dysprosium Holmium Erbium Thulium Ytterbium
Lutetium Hafnium Tantalum Tungsten Rhenium Osmium Iridium Platinum Gold Mercury
Thallium Lead Bismuth Polonium Astatine Radon Francium Radium Actinium Thorium
Protactinium Uranium Neptunium Plutonium Americium Curium Berkelium Californium Einsteinium Fermium
Mendelevium Nobelium Lawrencium Rutherfordium Dubnium Seaborgium Bohrium Hassium Meitnerium Darmstadtium
Roentgenium Copernicium Nihonium Flerovium Moscovium Livermorium Tennessine Oganesson
""".split()

_DIGER_ADLAR_EN = {
    "Al": ("Aluminium",),
    "S": ("Sulphur",),
    "Cs": ("Caesium",),
    "W": ("Wolfram",),
}

_YARI_METALLER = {"B", "Si", "Ge", "As", "Sb", "Te"}
_AMETALLER = {"H", "C", "N", "O", "P", "S", "Se"}


def _grup_bul(no, sira, periyot, uzunluk):
    """sira: elementin kendi periyodundaki 1'den başlayan yeri."""
    if 57 <= no <= 71 or 89 <= no <= 103:
        return None
    if periyot == 1:
        return 1 if sira == 1 else 18
    if sira <= 2:
        return sira
    return 18 - (uzunluk - sira)


def _cesit_bul(no, sembol, grup):
    if 57 <= no <= 71:
        return LANTANIT
    if 89 <= no <= 103:
        return AKTINIT
    if sembol in _YARI_METALLER:
        return YARI_METAL
    if sembol in _AMETALLER:
        return AMETAL
    if grup == 1:
        return ALKALI
    if grup == 2:
        return TOPRAK_ALKALI
    if grup <= 12:
        return GECIS
    if grup == 17:
        return HALOJEN
    if grup == 18:
        return SOY_GAZ
    return DIGER_METAL


def _olustur():
    sonuc = []
    for periyot, satir in enumerate(_PERIYOTLAR, 1):
        parcalar = satir.split(",")
        for sira, parca in enumerate(parcalar, 1):
            sembol, ad = parca.split(" ")
            no = len(sonuc) + 1
            grup = _grup_bul(no, sira, periyot, len(parcalar))
            sonuc.append(Element(no, sembol, ad, grup, periyot,
                                 _cesit_bul(no, sembol, grup),
                                 _DIGER_ADLAR.get(sembol, ()),
                                 _ADLAR_EN[no - 1], _DIGER_ADLAR_EN.get(sembol, ())))
    return sonuc


ELEMENTLER = _olustur()
SEMBOLDEN = {e.sembol: e for e in ELEMENTLER}
