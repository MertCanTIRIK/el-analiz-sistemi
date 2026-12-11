# El Analiz Sistemi

[Türkçe](#türkçe) | [English](#english)

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?logo=opencv&logoColor=white)
![PyQt5](https://img.shields.io/badge/PyQt5-41CD52?logo=qt&logoColor=white)
![Tkinter](https://img.shields.io/badge/Tkinter-GUI-blue)

![Fotoğraf analizi](docs/ekran-goruntuleri/01-fotograf-analizi.png)

---

## Türkçe

### Hakkında
El fotoğrafını ya da kamera görüntüsünü işleyip avuç içindeki çizgi ve işaretleri bulan, bunları el haritası üzerindeki bölgelerle eşleştiren bir görüntü işleme projesidir. ENFA proje yarışması için geliştirilmiştir.

> ⚠️ Bu uygulama bir eğitim ve görüntü işleme projesidir. **Tıbbi teşhis aracı değildir**, sağlıkla ilgili kararlar için kullanılmamalıdır.

### Özellikler
- Kamera ile canlı analiz veya bilgisayardan fotoğraf seçerek analiz
- OpenCV ile elin dış çizgisini bulma ve görüntüyü iyileştirme (gürültü azaltma, kontrast iyileştirme, ten rengini ayırma)
- Avuç içindeki belirgin noktaları tespit edip el haritasındaki bölgelerle eşleştirme
- Sonuçları ayrı bir pencerede listeleme
- İki farklı arayüz: **PyQt5** ve **Tkinter**

### Dosyalar
| Dosya | Açıklama |
|---|---|
| `el_analiz_tkinter_v2.py` | Tkinter arayüzlü son sürüm |
| `ENFA PROJE 2. HALİ.py` | PyQt5 arayüzlü sürüm |
| `ENFA EL ANALİZİ 1. HALİ.py` | İlk PyQt5 sürümü |
| `tempCodeRunnerFile.py` | VS Code'un geçici dosyası, kullanılmaz |

### Kullanılan teknolojiler
- **Python 3**
- **OpenCV** (görüntü işleme), **NumPy**
- **PyQt5** ve **Tkinter** (masaüstü arayüz), **Pillow**

### Veritabanı
Veritabanı kullanmaz. Sonuçlar ekranda gösterilir.

### Kurulum
```bash
pip install opencv-python numpy pillow pyqt5
python el_analiz_tkinter_v2.py
```

### Kendinize uyarlama
- **El haritası:** Dosyanın başındaki `organ_konumlari` listesinde her bölgenin adı ve avuç üzerindeki konumu (0-1 arası oran) tanımlıdır. Bölge ekleyip çıkarabilir, konumlarını değiştirebilirsiniz.
- **Hassasiyet:** `isaret_bul` fonksiyonundaki eşik değerleriyle kaç işaret bulunacağını ayarlayabilirsiniz.
- **Renkler:** Tkinter sürümünde `bg_color`, `button_color` gibi tema renkleri `ElAnalizUygulamasi` sınıfının başındadır.

---

## English

### About
An image processing project that analyzes a hand photo or live camera image, detects lines and marks on the palm and maps them to regions on a hand chart. Built for the ENFA project competition.

> ⚠️ This is an educational image processing project. **It is not a medical diagnostic tool** and must not be used for health decisions.

### Features
- Live camera analysis or analysis of a selected photo
- Hand contour detection and image enhancement with OpenCV
- Detection of distinct points on the palm, matched to regions on the hand chart
- Results listed in a separate window
- Two interfaces: **PyQt5** and **Tkinter**

### Tech stack
Python 3, OpenCV, NumPy, PyQt5, Tkinter, Pillow. No database.

### Getting started
```bash
pip install opencv-python numpy pillow pyqt5
python el_analiz_tkinter_v2.py
```

### Customizing
- Edit the `organ_konumlari` list to change region names and their positions (0-1 ratios) on the palm.
- Tune the thresholds in `isaret_bul` to control how many marks are detected.
- Theme colors are defined at the top of the `ElAnalizUygulamasi` class.

---

**Geliştirici / Developer:** Mert Can Tırık

Tüm hakları saklıdır. Bu depo portföy amacıyla paylaşılmıştır. / All rights reserved. Shared for portfolio purposes.
