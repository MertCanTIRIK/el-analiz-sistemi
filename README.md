# El Analiz Sistemi

[Türkçe](#türkçe) | [English](#english)

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?logo=opencv&logoColor=white)
![PyQt5](https://img.shields.io/badge/PyQt5-41CD52?logo=qt&logoColor=white)
![Tkinter](https://img.shields.io/badge/Tkinter-GUI-blue)

![Kısa tanıtım videosu / Short demo](docs/ekran-goruntuleri/tanitim.gif)

| | |
|---|---|
| ![İşaretlerin bulunması](docs/ekran-goruntuleri/02-isaretler.png) Bulunan işaretler, PyQt5 sürümü / Detected marks, PyQt5 version | ![Fotoğraf analizi](docs/ekran-goruntuleri/01-fotograf-analizi.png) Tkinter sürümü / Tkinter version |

<sub>Görüntülerde gerçek bir el fotoğrafı değil, çizilmiş örnek bir el kullanılmıştır. / The images use a drawn sample hand, not a real photo.</sub>

> ⚠️ Bu uygulama bir eğitim ve görüntü işleme projesidir. **Tıbbi teşhis aracı değildir**, sağlıkla ilgili kararlar için kullanılmamalıdır.
>
> ⚠️ This is an educational image processing project. **It is not a medical diagnostic tool** and must not be used for health decisions.

---

## Türkçe

### Bu proje ne işe yarar?
Bilgisayarın bir fotoğrafa bakıp "burada bir el var, avuç içinde de şu işaretler var" diyebilmesini gösteren bir görüntü işleme projesidir. El fotoğrafını ya da kamera görüntüsünü alır, elin dış çizgisini yeşille çizer, avuç içindeki küçük belirgin işaretleri bulup kırmızıyla numaralandırır. ENFA proje yarışması için geliştirilmiştir.

### Nasıl kullanılır?
1. **Fotoğraf ile Analiz** düğmesine basıp bilgisayardan bir el fotoğrafı seçersiniz. Kameranız varsa **Kamera ile Analiz** de kullanılabilir.
2. Program elin çizgisini ve bulduğu işaretleri fotoğrafın üzerinde gösterir.
3. "Sonuçları görmek ister misiniz?" sorusuna evet derseniz sonuç listesi ayrı bir pencerede açılır.

En iyi sonuç için elin tamamı görünmeli, arka plan sade ve ışık iyi olmalıdır.

### Program arka planda ne yapıyor?
1. Fotoğrafın karşıtlığını artırır ve pürüzleri azaltır.
2. Ten rengine benzeyen alanı ayırır, en büyük parçayı "el" kabul eder.
3. El içinde boyutu ve şekli uygun olan küçük işaretleri arar.
4. Bulunan işaretleri sırayla numaralandırır ve program içindeki sabit listeyle eşleştirir.

Sonuç listesi hazır yazılmış bir listedir ve işaretlerin bulunma sırasına göre gösterilir. Bilimsel ya da tıbbi bir anlamı yoktur.

### Dosyalar
| Dosya | Açıklama |
|---|---|
| `el_analiz_pyqt5_v2.py` | PyQt5 arayüzlü sürüm. **Denemek için bununla başlayın.** |
| `el_analiz_pyqt5_v1.py` | İlk PyQt5 sürümü |
| `el_analiz_tkinter.py` | Tkinter arayüzlü sürüm |
| `requirements.txt` | Gerekli Python paketleri |

### Kullanılan teknolojiler
| Teknoloji | Ne için kullanıldı? |
|---|---|
| **Python 3** | Programın kendisi |
| **OpenCV** ve **NumPy** | Görüntüyü işleme, eli ve işaretleri bulma |
| **PyQt5** ve **Tkinter** | Pencereler ve düğmeler |
| **Pillow** | Fotoğrafı ekranda gösterme |

### Veritabanı
Bu projede veritabanı yoktur. Fotoğraflar ve sonuçlar hiçbir yere kaydedilmez, sadece ekranda gösterilir. İnternet bağlantısı da gerekmez.

### Kurulum
**1. Projeyi indirin.** İki yoldan biri yeterlidir:

- **Kolay yol:** Bu sayfanın üstündeki yeşil **Code** düğmesine basın, **Download ZIP** seçin ve inen dosyayı klasöre çıkarın.
- **Git ile:**
  ```bash
  git clone https://github.com/MertCanTIRIK/el-analiz-sistemi.git
  cd el-analiz-sistemi
  ```

**2. Python'u kurun.** [python.org](https://www.python.org/downloads/) adresinden Python 3.10 veya üstünü indirin. Windows'ta kurulum ekranındaki **"Add python.exe to PATH"** kutusunu işaretleyin, yoksa komutlar çalışmaz.

**3. Proje klasöründe bir komut penceresi açın.** Windows'ta klasörün adres çubuğuna `cmd` yazıp Enter'a basmanız yeterli.

**4. Gerekli paketleri kurun:**
```bash
pip install -r requirements.txt
```

**5. Çalıştırın:**
```bash
python el_analiz_pyqt5_v2.py
```

### Sık karşılaşılan sorunlar
| Sorun | Çözüm |
|---|---|
| Tkinter sürümünde düğmeler görünmüyor | Bilinen bir yerleşim sorunudur. PyQt5 sürümünü kullanın. |
| "Kamera açılamadı" | Kamerayı kullanan başka programı kapatın ve kamera iznini kontrol edin. |
| Hiç işaret bulunmuyor | Işığı iyi, arka planı sade bir fotoğraf deneyin. |
| Linux'ta "Qt platform plugin" hatası | `pip uninstall opencv-python` ve ardından `pip install opencv-python-headless` çalıştırın. |

### Kendinize uyarlama
- **Hassasiyet:** `isaret_bul` fonksiyonundaki `30 < alan < 300` gibi sınırları değiştirerek daha çok veya daha az işaret buldurabilirsiniz.
- **Sonuç yazıları:** `hastalik_analizi` fonksiyonundaki liste.
- **Renkler:** Tkinter sürümünde `ElAnalizUygulamasi` sınıfının başındaki `bg_color` ve `button_color` gibi değerler.

---

## English

### What does this project do?
It is an image processing project that shows how a computer can look at a picture and say "there is a hand here, and these are the marks on the palm". It takes a photo or a camera image, draws the outline of the hand in green, then finds small distinct marks on the palm and numbers them in red. It was built for the ENFA project competition.

### How do you use it?
1. Press **Fotoğraf ile Analiz** (Analyze a photo) and choose a hand photo. With a webcam you can also use **Kamera ile Analiz** (Analyze with camera).
2. The program shows the hand outline and the marks it found on top of the photo.
3. If you answer yes to the question that follows, the result list opens in a separate window.

For best results the whole hand should be visible, on a plain background and in good light.

### What happens behind the scenes?
1. The contrast of the photo is improved and noise is reduced.
2. The skin-colored area is separated and the largest piece is treated as the hand.
3. Small marks with a suitable size and shape are searched inside the hand.
4. The marks are numbered in order and matched with a fixed list inside the program.

The result list is pre-written text shown in the order the marks are found. It has no scientific or medical meaning.

### Files
| File | Description |
|---|---|
| `el_analiz_pyqt5_v2.py` | PyQt5 version. **Start with this one.** |
| `el_analiz_pyqt5_v1.py` | First PyQt5 version |
| `el_analiz_tkinter.py` | Tkinter version |
| `requirements.txt` | Required Python packages |

### Tech stack
| Technology | Used for |
|---|---|
| **Python 3** | The program itself |
| **OpenCV** and **NumPy** | Image processing, finding the hand and the marks |
| **PyQt5** and **Tkinter** | Windows and buttons |
| **Pillow** | Showing the photo on screen |

### Database
This project has no database. Photos and results are not saved anywhere; they are only shown on screen. No internet connection is needed.

### Installation
**1. Download the project.** Either way works:

- **Easy way:** press the green **Code** button at the top of this page, choose **Download ZIP** and extract the file.
- **With Git:**
  ```bash
  git clone https://github.com/MertCanTIRIK/el-analiz-sistemi.git
  cd el-analiz-sistemi
  ```

**2. Install Python.** Get Python 3.10 or newer from [python.org](https://www.python.org/downloads/). On Windows, tick **"Add python.exe to PATH"** in the installer, otherwise the commands will not work.

**3. Open a command window in the project folder.** On Windows, type `cmd` in the folder's address bar and press Enter.

**4. Install the required packages:**
```bash
pip install -r requirements.txt
```

**5. Run it:**
```bash
python el_analiz_pyqt5_v2.py
```

### Common problems
| Problem | Solution |
|---|---|
| Buttons are missing in the Tkinter version | This is a known layout issue. Use the PyQt5 version. |
| "Kamera açılamadı" (camera could not be opened) | Close other programs using the camera and check the camera permission. |
| No marks are found | Try a photo with good light and a plain background. |
| "Qt platform plugin" error on Linux | Run `pip uninstall opencv-python`, then `pip install opencv-python-headless`. |

### Customizing
- **Sensitivity:** change limits such as `30 < alan < 300` in the `isaret_bul` function to find more or fewer marks.
- **Result texts:** the list in the `hastalik_analizi` function.
- **Colors:** values such as `bg_color` and `button_color` at the top of the `ElAnalizUygulamasi` class in the Tkinter version.

---

**Geliştirici / Developer:** Mert Can Tırık

Tüm hakları saklıdır. Bu depo portföy amacıyla paylaşılmıştır. / All rights reserved. Shared for portfolio purposes.
