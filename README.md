<div align="center">

# 🚀 AeroClick Ultra

### Yapay Zekâ Destekli El Hareketi ile Bilgisayar Kontrol Sistemi

<img src="https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python">
<img src="https://img.shields.io/badge/OpenCV-Görüntü%20İşleme-green?style=for-the-badge&logo=opencv">
<img src="https://img.shields.io/badge/MediaPipe-AI%20Tracking-orange?style=for-the-badge">
<img src="https://img.shields.io/badge/Platform-Windows-blue?style=for-the-badge&logo=windows">

<br><br>

> Bilgisayarınızı sadece el hareketleriyle kontrol edin.  
> Yapay zekâ destekli jest algılama ve ultra düşük gecikmeli takip sistemi.

</div>

---

# ✨ Özellikler

## 🖐️ Gerçek Zamanlı El Takibi
MediaPipe destekli gelişmiş yapay zekâ el landmark sistemi.

## ⚡ Ultra Düşük Gecikme
Optimize edilmiş işlem yapısıyla ultra akıcı imleç deneyimi.

## 🎯 Akıllı İmleç Yumuşatma
Dynamic EMA Filter sayesinde profesyonel seviyede akıcı hareket.

## 🖱️ Tam Mouse Kontrolü

- Sol Tık
- Sağ Tık
- Sürükle & Bırak
- Hassas İmleç Hareketi

## 📜 Hareket ile Scroll
El hareketleriyle dikey kaydırma kontrolü.

## 🔊 Ses Kontrolü
Parmak hareketleriyle sistem sesini artırıp azaltma.

## 😴 Akıllı Uyku Modu
Yumruk jesti ile sistemi aktif/pasif hale getirme.

## 🖥️ Sistem Tepsisi Desteği
Arka planda çalışan tray destekli yapı.

## 🔔 Sesli Bildirimler
Windows sistem sesleriyle geri bildirim.

---

# 🎮 Hareket Kontrolleri

| Hareket | İşlev |
|---|---|
| 👆 İşaret + Başparmak | Sol Tık / Sürükleme |
| 🤏 Serçe + Başparmak | Sağ Tık |
| 🤌 Yüzük + Başparmak | Scroll |
| ✌️ Orta Parmak + Başparmak | Ses Kontrolü |
| ✊ Yumruk (1.5 sn) | Uyku Modu |

---

# ⚙️ Ayarlar ve Kalibrasyon

İlk çalıştırmada klasörde `config.json` otomatik oluşur (kamera index, eşik değerleri, gecikmeler). Elle düzenlenebilir.

Sistem tepsisi menüsünden **"Kalibrasyonu Başlat"** seçilirse her jest için 3 saniyelik örnekleme yapılır, eşikler otomatik hesaplanıp `config.json`'a yazılır.

`config.json` içindeki `monitor_index` ile hangi ekranda imlecin hareket edeceği seçilir: `-1` (varsayılan) tüm sanal masaüstü, `0,1,2...` ise `screeninfo` ile tespit edilen belirli monitör.

Sistem tepsisi menüsünden **"Debug Penceresi (FPS/İskelet) Aç/Kapat"** ile anlık FPS ve el iskeleti gösteren bir kamera penceresi açılır/kapanır.

---

# 🧪 Test ve Paketleme

```bash
pip install -r requirements-dev.txt
python -m pytest -v
```

`.exe` derlemek için (Windows):

```powershell
./build.ps1
```

Çıktı: `dist/AeroClickUltra.exe`. `main.py`'den `pyinstaller aeroclick.spec` ile de doğrudan derlenebilir. `.github/workflows/ci.yml` her push/PR'da testleri çalıştırır, `v*` tag'inde `.exe`'yi derleyip artifact olarak yükler.

---

# 🧠 Kullanılan Teknolojiler

| Teknoloji | Açıklama |
|---|---|
| Python | Ana programlama dili |
| OpenCV | Kamera görüntü işleme |
| MediaPipe | Yapay zekâ el takibi |
| Pynput | Mouse & klavye kontrolü |
| PyStray | Sistem tepsisi |
| Pillow | Tray ikon oluşturma |
| ctypes | Windows API erişimi |
| WinSound | Sesli bildirim sistemi |

---

# ⚙️ Kurulum

## 1️⃣ Repoyu Klonla

```bash
git clone https://github.com/ardairmk55/AeroClick.git
cd AeroClick
```

---

## 2️⃣ Gerekli Paketleri Kur

```bash
pip install opencv-python mediapipe pynput pystray pillow
```

---

## 3️⃣ Programı Çalıştır

```bash
python main.py
```

---

# 📂 Proje Yapısı

```text
AeroClick/
│
├── main.py            (giriş noktası)
├── vision.py          (kamera + MediaPipe + jest döngüsü)
├── display.py         (coklu monitor tespiti)
├── gestures.py        (oran hesapları, EMA filtresi)
├── input_control.py   (mouse/klavye/ses)
├── tray.py            (sistem tepsisi ikonu)
├── config.py          (config.json yükle/kaydet)
├── config.json         (otomatik oluşur)
├── tests/             (pytest birim testleri)
├── aeroclick.spec     (PyInstaller derleme tanımı)
├── build.ps1          (exe derleme script'i)
├── .github/workflows/ci.yml  (test + exe derleme)
├── README.md
├── requirements.txt
├── requirements-dev.txt
└── LICENSE
```

---

# 🚀 Performans Optimizasyonları

- Dynamic EMA Motion Filter
- Windows API hızlandırması
- Düşük CPU kullanımı
- Deadzone filtreleme
- Inline koordinat hesaplama
- Optimize edilmiş jest algılama
- Dinamik hareket ölçekleme

---

# 🧠 Çalışma Mantığı

```text
Webcam Görüntüsü
        ↓
MediaPipe El Takibi
        ↓
Landmark Analizi
        ↓
Jest Algılama
        ↓
Mouse / Klavye Komutları
```

---

# 🔥 Gelişmiş Özellikler

## 🎯 Dynamic EMA Filter

İmleç hareketlerini ultra akıcı hale getirir.

## 🧠 Adaptive Gesture Detection

El boyutuna göre otomatik hassasiyet ayarı yapar.

## ⚡ Yüksek Performanslı Takip

Düşük gecikmeli ve hızlı tepki veren sistem.

## 😴 Smart Sleep System

Yanlış hareketleri önlemek için akıllı pasif mod sistemi.

---

# 🖥️ Sistem Gereksinimleri

- Windows 10 / 11
- Python 3.10+
- Webcam
- Minimum 4GB RAM
- Modern işlemci önerilir

---

# 📸 Önizleme

<div align="center">

<img src="https://raw.githubusercontent.com/google/mediapipe/master/docs/images/hand_landmarks.png" width="700">

</div>

---

# 📌 Planlanan Güncellemeler

- 🎮 Oyun Modu
- 🤖 Özel Yapay Zekâ Jest Eğitimi
- 🌙 Modern Arayüz Sistemi
- ☁️ Bulut Profil Sistemi
- 🧠 Kişisel Jest Tanımlama

---

# 🛡️ Gizlilik

AeroClick tamamen lokal çalışır.

- ❌ Veri toplamaz
- ❌ Kamera kaydı yapmaz
- ❌ İnternet bağlantısı gerektirmez
- ✅ Tamamen çevrimdışı çalışır

---

# 👨‍💻 Geliştirici

## Arda Irmak

### Software Developer & Full Stack Developer

Bildiği Teknolojiler:

- Python
- Flask
- HTML
- CSS
- JavaScript
- C#

---

# ⭐ Destek

Projeyi beğendiysen:

- ⭐ Repo’ya yıldız vermeyi unutma
- 🍴 Fork oluştur
- 🚀 Katkıda bulun
- 🧠 Fikirlerini paylaş

---

# 📜 Lisans

MIT License

---

<div align="center">

# 💙 AeroClick Ultra

### “Bilgisayarını hareketlerinle kontrol et.”

</div>