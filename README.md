# Periyodik Tablo Çalışması · Periodic Table Trainer

[Türkçe](#türkçe) | [English](#english)

---

## Türkçe

Öğrencilerin periyodik tablodaki elementleri ve özelliklerini ezberlemesini kolaylaştıran bir masaüstü uygulaması. Ekrana bir elementin sembolü gelir; adını, grubunu, periyodunu ve çeşidini cevaplarsın.

### Özellikler

- 118 elementin tamamı
- İlk 20 element, tüm tablo veya seçtiğin element çeşitleriyle çalışma
- Nelerin sorulacağını seçme: ad, grup, periyot, çeşit
- Temel (4) veya ayrıntılı (10) çeşit; 1–18 veya A/B grup numarası
- Bildiğin ve bilemediğin elementleri gösteren geçmiş
- Türkçe ve İngilizce, açık ve karanlık tema

### Kurulum (Windows, Python gerekmez)

1. [Son sürüm sayfasından](https://github.com/Lecear/Lecear-periodic-table-trainer/releases/latest) `PeriodicTableTrainer.exe` dosyasını indir.
2. Dosyayı kendine ait bir klasöre koy (ör. Belgeler içinde yeni bir klasör). Geçmişin ve ayarların bu klasöre kaydedilir.
3. Dosyaya çift tıkla. "Windows kişisel bilgisayarınızı korudu" uyarısı çıkarsa **Ek bilgi** → **Yine de çalıştır** seç. Uyarı, dosya dijital olarak imzalı olmadığı için çıkar.

Sayfada exe dosyası yoksa aşağıdaki Python yolunu kullan.

### Windows uyarı verirse

Exe dijital olarak imzalı olmadığı için Windows ya da tarayıcın onu tanımayabilir. Dosyayı yalnızca bu deponun sürüm sayfasından indirdiysen devam et.

- **Tarayıcı indirmeyi engellerse (Edge):** İndirilenler listesinde dosyanın yanındaki **…** → **Sakla** → **Daha fazla göster** → **Yine de sakla**.
- **"Windows kişisel bilgisayarınızı korudu" ekranı:** **Ek bilgi** → **Yine de çalıştır**.
- **"Yine de çalıştır" görünmüyorsa:** Dosyaya sağ tıkla → **Özellikler** → en altta **Engellemeyi kaldır** kutusunu işaretle → **Tamam**.
- **Yine açılmıyorsa** (Akıllı Uygulama Denetimi ya da antivirüs engelliyorsa): Güvenlik korumalarını kapatma; aşağıdaki Python yolunu kullan.

Uygulama internete bağlanmaz, güvenlik duvarında izin vermen gerekmez.

### Python ile çalıştırma

1. **Python'u kur.** [python.org/downloads](https://www.python.org/downloads/) adresinden güncel sürümü indirip kur. Ek paket gerekmez.
2. **Uygulamayı indir.** Bu sayfanın üstündeki yeşil **Code** düğmesine bas, **Download ZIP** seçeneğine tıkla.
3. **ZIP dosyasını aç.** İndirilen dosyaya sağ tıkla, **Tümünü ayıkla** de. Dosyaların hepsi aynı klasörde kalmalı.
4. **Çalıştır.** Klasördeki `app.pyw` dosyasına çift tıkla. Windows hangi programla açılacağını sorarsa **Python** seç.
5. **Dilini seç** ve çalışmaya başla.

Git kullanıyorsan 2. ve 3. adım yerine:

```
git clone https://github.com/Lecear/Lecear-periodic-table-trainer.git
```

### Sorun çıkarsa

- **Çift tıklayınca açılmıyor:** ZIP dosyasını ayıkladığından emin ol. PowerShell'i açıp `py install default` komutunu çalıştır, sonra tekrar dene.
- **Hata mesajını görmek için:** Uygulama klasöründe PowerShell açıp `py app.pyw` komutunu çalıştır.

Uygulama yalnızca Windows'ta denenmiştir. Geçmişin ve ayarların kendi bilgisayarında, exe'nin veya `app.pyw` dosyasının bulunduğu klasörde saklanır.

---

## English

A desktop app that helps students memorise the elements of the periodic table and their properties. You are shown an element's symbol and answer its name, group, period and category.

### Features

- All 118 elements
- Study the first 20 elements, the whole table, or the categories you choose
- Choose what is asked: name, group, period, category
- Basic (4) or detailed (10) categories; 1–18 or A/B group numbering
- A history of the elements you knew and did not know
- Turkish and English, light and dark themes

### Installation (Windows, no Python needed)

1. Download `PeriodicTableTrainer.exe` from the [latest release page](https://github.com/Lecear/Lecear-periodic-table-trainer/releases/latest).
2. Put the file in a folder of its own (for example a new folder in Documents). Your history and settings are saved there.
3. Double-click the file. If you see "Windows protected your PC", choose **More info** → **Run anyway**. The warning appears because the file is not digitally signed.

If there is no exe on that page, use the Python method below.

### If Windows shows a warning

The exe is not digitally signed, so Windows or your browser may not recognise it. Continue only if you downloaded it from this repository's release page.

- **The browser blocks the download (Edge):** In the downloads list, click **…** next to the file → **Keep** → **Show more** → **Keep anyway**.
- **"Windows protected your PC" screen:** **More info** → **Run anyway**.
- **There is no "Run anyway":** Right-click the file → **Properties** → tick **Unblock** at the bottom → **OK**.
- **It still will not open** (blocked by Smart App Control or an antivirus): Do not turn off your protection; use the Python method below.

The app does not connect to the internet, so no firewall permission is needed.

### Running with Python

1. **Install Python.** Download and install the latest version from [python.org/downloads](https://www.python.org/downloads/). No extra packages are needed.
2. **Download the app.** Click the green **Code** button at the top of this page, then **Download ZIP**.
3. **Extract the ZIP file.** Right-click the downloaded file and choose **Extract All**. Keep all the files in the same folder.
4. **Run it.** Double-click `app.pyw` in the folder. If Windows asks which program to use, choose **Python**.
5. **Choose your language** and start studying.

If you use Git, you can do this instead of steps 2 and 3:

```
git clone https://github.com/Lecear/Lecear-periodic-table-trainer.git
```

### Troubleshooting

- **Nothing happens on double-click:** Make sure you extracted the ZIP file. Open PowerShell, run `py install default`, then try again.
- **To see the error message:** Open PowerShell in the app folder and run `py app.pyw`.

The app has only been tested on Windows. Your history and settings are stored on your own computer, in the folder that holds the exe or `app.pyw`.
