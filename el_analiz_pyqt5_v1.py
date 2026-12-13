import cv2
import numpy as np
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                           QHBoxLayout, QPushButton, QLabel, QFileDialog, 
                           QMessageBox, QFrame, QDialog, QScrollArea, QGraphicsDropShadowEffect)
from PyQt5.QtCore import Qt, QTimer, QSize, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import QImage, QPixmap, QFont, QColor, QPalette

# El fotoğrafı yaklaşık oranlar (x, y) - (0-1 arası)
organ_konumlari = [
    {"isim": "Sinüzit", "koordinat": (0.10, 0.08)},
    {"isim": "Gözler", "koordinat": (0.25, 0.08)},
    {"isim": "Kulaklar", "koordinat": (0.40, 0.08)},
    {"isim": "Orta içkulak denge", "koordinat": (0.55, 0.08)},
    {"isim": "Akciğerler", "koordinat": (0.70, 0.08)},
    {"isim": "Omur", "koordinat": (0.85, 0.08)},
    {"isim": "Kalp", "koordinat": (0.50, 0.30)},
    {"isim": "Kalın Bağırsak", "koordinat": (0.50, 0.80)},
    {"isim": "Karaciğer", "koordinat": (0.65, 0.45)},
    {"isim": "Safra kesesi", "koordinat": (0.60, 0.55)},
    {"isim": "Böbrekler", "koordinat": (0.40, 0.55)},
    {"isim": "Böbreküstü bezi", "koordinat": (0.40, 0.45)},
    {"isim": "Mide", "koordinat": (0.50, 0.60)},
    {"isim": "Mesane", "koordinat": (0.50, 0.95)},
    {"isim": "Onikiparmak bağırsağı", "koordinat": (0.55, 0.70)},
    {"isim": "Tiroid", "koordinat": (0.15, 0.30)},
    {"isim": "Boyun", "koordinat": (0.20, 0.35)},
    {"isim": "Boğaz bademcik", "koordinat": (0.25, 0.40)},
    {"isim": "Hipofiz Epifiz", "koordinat": (0.30, 0.45)},
    {"isim": "Hipotalamus", "koordinat": (0.35, 0.50)},
    {"isim": "Kalp", "koordinat": (0.50, 0.30)},  # Tekrarı var
    {"isim": "Solar plexsus", "koordinat": (0.50, 0.65)},
    {"isim": "Rahim - Prostat / Yumurtalık - Testis", "koordinat": (0.50, 0.98)},
    {"isim": "Omurilik", "koordinat": (0.10, 0.90)},
]

def isaret_bul(goruntu):
    # Görüntü ön işleme iyileştirmeleri
    sonuc_goruntu = goruntu.copy()
    
    # Adaptif kontrast iyileştirme (CLAHE)
    lab = cv2.cvtColor(goruntu, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
    cl = clahe.apply(l)
    limg = cv2.merge((cl,a,b))
    goruntu = cv2.cvtColor(limg, cv2.COLOR_LAB2BGR)
    
    # Gürültü azaltma ve keskinleştirme
    goruntu = cv2.bilateralFilter(goruntu, 9, 75, 75)  # Daha iyi gürültü azaltma
    kernel_sharpening = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
    goruntu = cv2.filter2D(goruntu, -1, kernel_sharpening)
    
    # HSV dönüşümü ve geliştirilmiş cilt tespiti
    hsv = cv2.cvtColor(goruntu, cv2.COLOR_BGR2HSV)
    alt_sinir = np.array([0, 20, 70], dtype=np.uint8)
    ust_sinir = np.array([25, 255, 255], dtype=np.uint8)
    cilt_maskesi = cv2.inRange(hsv, alt_sinir, ust_sinir)
    
    # Morfolojik işlemler
    kernel = np.ones((5,5), np.uint8)
    cilt_maskesi = cv2.morphologyEx(cilt_maskesi, cv2.MORPH_OPEN, kernel, iterations=2)
    cilt_maskesi = cv2.morphologyEx(cilt_maskesi, cv2.MORPH_CLOSE, kernel, iterations=2)
    cilt_maskesi = cv2.dilate(cilt_maskesi, kernel, iterations=1)
    
    gri = cv2.cvtColor(goruntu, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(goruntu, cv2.COLOR_BGR2HSV)
    alt_sinir = np.array([0, 20, 70], dtype=np.uint8)
    ust_sinir = np.array([20, 255, 255], dtype=np.uint8)
    cilt_maskesi = cv2.inRange(hsv, alt_sinir, ust_sinir)
    
    kernel = np.ones((5,5), np.uint8)
    cilt_maskesi = cv2.morphologyEx(cilt_maskesi, cv2.MORPH_OPEN, kernel)
    cilt_maskesi = cv2.morphologyEx(cilt_maskesi, cv2.MORPH_CLOSE, kernel)
    
    konturlar, _ = cv2.findContours(cilt_maskesi, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if not konturlar:
        return [], sonuc_goruntu
    
    el_konturu = max(konturlar, key=cv2.contourArea)
    cv2.drawContours(sonuc_goruntu, [el_konturu], -1, (0, 255, 0), 2)
    
    el_maskesi = np.zeros_like(gri)
    cv2.drawContours(el_maskesi, [el_konturu], -1, 255, -1)
    gri = cv2.bitwise_and(gri, gri, mask=el_maskesi)
    gri = cv2.GaussianBlur(gri, (5, 5), 0)
    ikili = cv2.adaptiveThreshold(gri, 255, cv2.ADAPTIVE_THRESH_MEAN_C, 
                                cv2.THRESH_BINARY_INV, 21, 5)
    
    kernel = np.ones((3,3), np.uint8)
    ikili = cv2.morphologyEx(ikili, cv2.MORPH_OPEN, kernel, iterations=1)
    ikili = cv2.morphologyEx(ikili, cv2.MORPH_CLOSE, kernel, iterations=2)
    
    kenarlar = cv2.Canny(ikili, 50, 150)
    konturler, _ = cv2.findContours(kenarlar, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    isaretler = []
    
    # İşaret tespit parametreleri
    for kontur in konturler:
        alan = cv2.contourArea(kontur)
        
        # Alan kontrolü düzeltildi
        if 30 < alan < 300:  # Alan aralığı daraltıldı
            epsilon = 0.03 * cv2.arcLength(kontur, True)
            yaklasik = cv2.approxPolyDP(kontur, epsilon, True)
            
            hull = cv2.convexHull(kontur)
            hull_alan = cv2.contourArea(hull)
            if hull_alan > 0:
                solidite = float(alan) / hull_alan
                
                # Şekil doğrulama kriterleri sıkılaştırıldı
                if solidite > 0.8:  # Solidite eşiği ayarlandı
                    M = cv2.moments(kontur)
                    if M["m00"] != 0:
                        cx = int(M["m10"] / M["m00"])
                        cy = int(M["m01"] / M["m00"])
                        
                        rect = cv2.minAreaRect(kontur)
                        aci = abs(rect[2])
                        if aci > 45:
                            aci = 90 - aci
                            
                        # Açı kontrolü sıkılaştırıldı
                        if aci < 15 and cv2.pointPolygonTest(el_konturu, (cx, cy), False) >= 0:
                            koseler = len(yaklasik)
                            if 3 <= koseler <= 6:  # Köşe sayısı sınırlandırıldı
                                x, y, w, h = cv2.boundingRect(kontur)
                                aspect_ratio = float(w)/h
                                
                                # En-boy oranı sıkılaştırıldı
                                if 0.7 <= aspect_ratio <= 1.3:
                                    isaretler.append({"tip": "+", "konum": (cx, cy)})
                                    cv2.circle(sonuc_goruntu, (cx, cy), 15, (0, 0, 255), 2)
                                    cv2.line(sonuc_goruntu, (cx-8, cy), (cx+8, cy), (0, 0, 255), 2)
                                    cv2.line(sonuc_goruntu, (cx, cy-8), (cx, cy+8), (0, 0, 255), 2)
                                    cv2.drawContours(sonuc_goruntu, [kontur], -1, (0, 0, 255), 2)
                                    cv2.putText(sonuc_goruntu, f"{len(isaretler)}:+", 
                                              (cx+10, cy-10), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
    
    return isaretler, sonuc_goruntu

def hastalik_analizi(isaretler, img_shape):
    dogrulanmis_isaretler = []
    
    for isaret in isaretler:
        x, y = isaret["konum"]
        
        # Kenar kontrolü düzeltildi
        if (0.1 * img_shape[0] < y < 0.9 * img_shape[0] and 
            0.1 * img_shape[1] < x < 0.9 * img_shape[1]):
            
            uzaklik_kontrolu = True
            for mevcut in dogrulanmis_isaretler:
                mx, my = mevcut["konum"]
                mesafe = np.sqrt((x-mx)**2 + (y-my)**2)  # Kare alma operatörü düzeltildi
                if mesafe < 30:  # Minimum mesafe azaltıldı
                    uzaklik_kontrolu = False
                    break
            
            if uzaklik_kontrolu:
                dogrulanmis_isaretler.append(isaret)
    
    # Mevcut hastalık analizi kodu
    hastaliklar = []
    for i, isaret in enumerate(dogrulanmis_isaretler, 1):
        x, y = isaret["konum"]
        
        if i == 1:
            bolge = "Sinüzit"
            hastaliklar.append(f"İşaret {i} ({bolge}): Periferik nöropati, sinüzit oluşumu, nevralji")
        elif i == 2:
            bolge = "Gözler"
            hastaliklar.append(f"İşaret {i} ({bolge}): Göz kuruluğu, katarakt, glokom")
        elif i == 3:
            bolge = "Kulaklar"
            hastaliklar.append(f"İşaret {i} ({bolge}): Otit, kulak çınlaması, işitme kaybı")
        elif i == 4:
            bolge = "Orta içkulak denge"
            hastaliklar.append(f"İşaret {i} ({bolge}): Vertigo, denge bozuklukları")
        elif i == 5:
            bolge = "Akciğerler"
            hastaliklar.append(f"İşaret {i} ({bolge}): Astım, bronşit, KOAH")
        elif i == 6:
            bolge = "Omur"
            hastaliklar.append(f"İşaret {i} ({bolge}): Disk hernisi, omurga eğriliği")
        elif i == 7:
            bolge = "Kalp"
            hastaliklar.append(f"İşaret {i} ({bolge}): Aritmi, hipertansiyon, kalp yetmezliği")
        elif i == 10:
            bolge = "Kalın Bağırsak"
            hastaliklar.append(f"İşaret {i} ({bolge}): Kolit, irritabl bağırsak sendromu")
        elif i == 11:
            bolge = "Karaciğer"
            hastaliklar.append(f"İşaret {i} ({bolge}): Hepatit, karaciğer yağlanması")
        elif i == 12:
            bolge = "Safra kesesi"
            hastaliklar.append(f"İşaret {i} ({bolge}): Safra taşı, kolesistit")
        elif i == 13:
            bolge = "Böbrekler"
            hastaliklar.append(f"İşaret {i} ({bolge}): Böbrek taşı, nefrit")
        elif i == 14:
            bolge = "Böbreküstü bezi"
            hastaliklar.append(f"İşaret {i} ({bolge}): Addison hastalığı, Cushing sendromu")
        elif i == 15:
            bolge = "Mide"
            hastaliklar.append(f"İşaret {i} ({bolge}): Gastrit, ülser, reflü")
        elif i == 16:
            bolge = "Mesane"
            hastaliklar.append(f"İşaret {i} ({bolge}): Sistit, mesane taşı")
        elif i == 17:
            bolge = "Onikiparmak bağırsağı"
            hastaliklar.append(f"İşaret {i} ({bolge}): Ülser, duodenit")
        elif i == 18:
            bolge = "Tiroid"
            hastaliklar.append(f"İşaret {i} ({bolge}): Hipotiroidi, hipertiroidi")
        elif i == 19:
            bolge = "Boyun"
            hastaliklar.append(f"İşaret {i} ({bolge}): Boyun fıtığı, kas spazmı")
        elif i == 20:
            bolge = "Boğaz bademcik"
            hastaliklar.append(f"İşaret {i} ({bolge}): Tonsillit, farenjit")
        elif i == 21:
            bolge = "Hipofiz Epifiz"
            hastaliklar.append(f"İşaret {i} ({bolge}): Hormon bozuklukları")
        elif i == 22:
            bolge = "Hipotalamus"
            hastaliklar.append(f"İşaret {i} ({bolge}): Hormon dengesizliği")
        elif i == 23:
            bolge = "Kalp"
            hastaliklar.append(f"İşaret {i} ({bolge}): Aritmi, hipertansiyon, kalp yetmezliği")
        elif i == 24:
            bolge = "Solar plexsus"
            hastaliklar.append(f"İşaret {i} ({bolge}): Sindirim sistemi bozuklukları")
        elif i == 25:
            bolge = "Rahim - Prostat / Yumurtalık - Testis"
            hastaliklar.append(f"İşaret {i} ({bolge}): Üreme sistemi hastalıkları")
        elif i == 26:
            bolge = "Omurilik"
            hastaliklar.append(f"İşaret {i} ({bolge}): Omurilik yaralanmaları, disk hernisi")
    
    return hastaliklar

class SonucDialog(QDialog):
    def __init__(self, sonuc_text, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Analiz Sonuçları")
        self.setWindowFlags(Qt.Window | Qt.WindowMaximizeButtonHint | Qt.WindowMinimizeButtonHint)
        self.showMaximized()
        
        # Modern ve profesyonel stil
        self.setStyleSheet("""
            QDialog {
                background-color: #1e1e2e;
            }
            QLabel {
                color: #cdd6f4;
                font-size: 16px;
                font-family: 'Segoe UI', Arial;
            }
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QWidget#scrollContent {
                background-color: transparent;
            }
            QPushButton {
                background-color: #89b4fa;
                color: #1e1e2e;
                border: none;
                padding: 12px 24px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                min-width: 120px;
            }
            QPushButton:hover {
                background-color: #74c7ec;
            }
            QPushButton:pressed {
                background-color: #89dceb;
            }
        """)
        
        # Ana layout
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(25)
        main_layout.setContentsMargins(40, 40, 40, 40)
        
        # Başlık
        baslik = QLabel("Analiz Sonuçları")
        baslik.setStyleSheet("""
            QLabel {
                font-size: 32px;
                font-weight: bold;
                color: #89b4fa;
                padding: 20px;
                border-bottom: 2px solid #313244;
            }
        """)
        baslik.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(baslik)
        
        # Kaydırılabilir alan
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll_area.setStyleSheet("""
            QScrollBar:vertical {
                border: none;
                background: #313244;
                width: 10px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: #89b4fa;
                min-height: 20px;
                border-radius: 5px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)
        
        scroll_content = QWidget()
        scroll_content.setObjectName("scrollContent")
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(25)
        
        # Sonuçları madde madde ayırma
        sonuclar = sonuc_text.split("\n")
        for i, sonuc in enumerate(sonuclar, 1):
            if sonuc.strip():
                # Madde container
                madde_container = QFrame()
                madde_container.setStyleSheet("""
                    QFrame {
                        background-color: #313244;
                        border-radius: 15px;
                        padding: 20px;
                    }
                """)
                madde_layout = QVBoxLayout(madde_container)
                
                # Madde başlığı
                madde_label = QLabel(f"Madde {i}")
                madde_label.setStyleSheet("""
                    QLabel {
                        font-size: 24px;
                        font-weight: bold;
                        color: #89b4fa;
                        padding: 10px;
                    }
                """)
                madde_layout.addWidget(madde_label)
                
                # Sonuç metni
                sonuc_label = QLabel(sonuc)
                sonuc_label.setWordWrap(True)
                sonuc_label.setStyleSheet("""
                    QLabel {
                        color: #cdd6f4;
                        padding: 15px;
                        line-height: 1.6;
                        font-size: 16px;
                    }
                """)
                madde_layout.addWidget(sonuc_label)
                
                scroll_layout.addWidget(madde_container)
        
        scroll_layout.addStretch()
        scroll_area.setWidget(scroll_content)
        main_layout.addWidget(scroll_area)
        
        # Kapat butonu
        kapat_button = QPushButton("Kapat")
        kapat_button.setFixedWidth(200)
        kapat_button.clicked.connect(self.accept)
        main_layout.addWidget(kapat_button, alignment=Qt.AlignCenter)

class ElAnalizArayuzu(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("El Analiz Programı")
        
        # Modern ve profesyonel stil
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e2e;
            }
            QPushButton {
                background-color: #89b4fa;
                color: #1e1e2e;
                border: none;
                padding: 15px 25px;
                border-radius: 10px;
                font-size: 14px;
                font-weight: bold;
                min-width: 180px;
                margin: 8px;
            }
            QPushButton:hover {
                background-color: #74c7ec;
            }
            QPushButton:pressed {
                background-color: #89dceb;
            }
            QPushButton:disabled {
                background-color: #45475a;
                color: #6c7086;
            }
            QLabel {
                font-size: 14px;
                color: #cdd6f4;
                font-weight: 500;
                font-family: 'Segoe UI', Arial;
            }
            QFrame {
                background-color: #313244;
                border-radius: 15px;
                border: 1px solid #45475a;
            }
        """)
        
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)
        self.layout.setSpacing(25)
        self.layout.setContentsMargins(30, 30, 30, 30)
        
        # Başlık
        self.baslik_label = QLabel("El Analiz Sistemi")
        self.baslik_label.setStyleSheet("""
            QLabel {
                font-size: 42px;
                color: #89b4fa;
                font-weight: bold;
                padding: 25px;
                border: 2px solid #45475a;
                background-color: #313244;
                border-radius: 15px;
                margin-bottom: 20px;
            }
        """)
        self.baslik_label.setAlignment(Qt.AlignCenter)
        
        # Gölge efekti
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 80))
        shadow.setOffset(0, 0)
        self.baslik_label.setGraphicsEffect(shadow)
        
        self.layout.addWidget(self.baslik_label)
        
        # Görüntü alanı
        self.goruntu_label = QLabel()
        self.goruntu_label.setAlignment(Qt.AlignCenter)
        self.goruntu_label.setMinimumSize(800, 600)
        self.goruntu_label.setStyleSheet("""
            QLabel {
                background-color: #313244;
                border: 2px solid #45475a;
                border-radius: 15px;
                padding: 15px;
            }
        """)
        
        # Görüntü alanı için gölge efekti
        goruntu_shadow = QGraphicsDropShadowEffect()
        goruntu_shadow.setBlurRadius(20)
        goruntu_shadow.setColor(QColor(0, 0, 0, 80))
        goruntu_shadow.setOffset(0, 0)
        self.goruntu_label.setGraphicsEffect(goruntu_shadow)
        
        self.layout.addWidget(self.goruntu_label)
        
        # Buton çerçevesi
        self.button_frame = QFrame()
        self.button_frame.setStyleSheet("""
            QFrame {
                background-color: #313244;
                border-radius: 15px;
                padding: 20px;
                margin: 15px;
            }
        """)
        
        # Buton çerçevesi için gölge efekti
        button_shadow = QGraphicsDropShadowEffect()
        button_shadow.setBlurRadius(20)
        button_shadow.setColor(QColor(0, 0, 0, 80))
        button_shadow.setOffset(0, 0)
        self.button_frame.setGraphicsEffect(button_shadow)
        
        self.button_layout = QHBoxLayout(self.button_frame)
        self.button_layout.setSpacing(20)
        
        # Butonlar
        self.kamera_button = QPushButton("📷 Kamera ile Analiz")
        self.kamera_button.setIconSize(QSize(28, 28))
        self.kamera_button.clicked.connect(self.kamera_analiz)
        self.button_layout.addWidget(self.kamera_button)
        
        self.fotograf_button = QPushButton("🖼 Fotoğraf ile Analiz")
        self.fotograf_button.setIconSize(QSize(28, 28))
        self.fotograf_button.clicked.connect(self.fotograf_analiz)
        self.button_layout.addWidget(self.fotograf_button)
        
        self.cikis_button = QPushButton("❌ Çıkış")
        self.cikis_button.setIconSize(QSize(28, 28))
        self.cikis_button.clicked.connect(self.close)
        self.button_layout.addWidget(self.cikis_button)
        
        self.layout.addWidget(self.button_frame)
        
        # Sonuç etiketi ekle
        self.sonuc_label = QLabel("Sonuçlar burada görüntülenecek")
        self.sonuc_label.setStyleSheet("""
            QLabel {
                font-size: 16px;
                color: #cdd6f4;
                padding: 15px;
                background-color: #313244;
                border-radius: 10px;
                margin: 10px;
            }
        """)
        self.sonuc_label.setAlignment(Qt.AlignCenter)
        self.sonuc_label.setWordWrap(True)
        self.layout.addWidget(self.sonuc_label)
        
        self.kamera = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.kamera_guncelle)
        
        self.setMinimumSize(1000, 900)
    
    def analiz_sonuc_goster(self, sonuc_text, goruntu):
        cevap = QMessageBox.question(
            self,
            "Analiz Tamamlandı",
            "Analiz tamamlandı. Sonuçları görmek ister misiniz?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if cevap == QMessageBox.Yes:
            dialog = SonucDialog(sonuc_text, self)
            dialog.exec_()
        else:
            if self.kamera is not None:
                self.kamera.release()
                self.kamera = None
            self.kamera_button.setText("📷 Kamera ile Analiz")
            self.fotograf_button.setEnabled(True)
            self.sonuc_label.setText("Sonuçlar burada görüntülenecek")
            self.goruntu_label.clear()
    
    def kamera_analiz(self):
        if self.kamera is None:
            self.kamera = cv2.VideoCapture(0)
            self.timer.start(30)
            self.kamera_button.setText("Fotoğraf Çek")
            self.fotograf_button.setEnabled(False)
        else:
            ret, frame = self.kamera.read()
            if ret:
                frame = cv2.flip(frame, 1)
                isaretler, islenmiş_goruntu = isaret_bul(frame.copy())
                
                if isaretler:
                    hastaliklar = hastalik_analizi(isaretler, frame.shape)
                    sonuc_text = "Tespit edilen rahatsızlıklar:\n\n"
                    for hastalik in hastaliklar:
                        sonuc_text += f"• {hastalik}\n"
                else:
                    sonuc_text = "Herhangi bir + işareti tespit edilemedi."
                
                self.goruntu_goster(islenmiş_goruntu)
                self.analiz_sonuc_goster(sonuc_text, islenmiş_goruntu)
    
    def kamera_guncelle(self):
        if self.kamera is not None:
            ret, frame = self.kamera.read()
            if ret:
                frame = cv2.flip(frame, 1)
                self.goruntu_goster(frame)
    
    def fotograf_analiz(self):
        dosya_yolu, _ = QFileDialog.getOpenFileName(
            self, "Fotoğraf Seç", "", "Resim Dosyaları (*.png *.jpg *.jpeg *.bmp)"
        )
        
        if dosya_yolu:
            try:
                dosya_yolu = os.path.normpath(dosya_yolu)
                goruntu = cv2.imdecode(np.fromfile(dosya_yolu, dtype=np.uint8), cv2.IMREAD_COLOR)
                
                if goruntu is None:
                    QMessageBox.warning(self, "Hata", "Fotoğraf okunamadı! Lütfen başka bir fotoğraf deneyin.")
                    return
                
                max_boyut = 800
                h, w = goruntu.shape[:2]
                if h > max_boyut or w > max_boyut:
                    if h > w:
                        yeni_h = max_boyut
                        yeni_w = int(w * max_boyut / h)
                    else:
                        yeni_w = max_boyut
                        yeni_h = int(h * max_boyut / w)
                    goruntu = cv2.resize(goruntu, (yeni_w, yeni_h))
                
                isaretler, islenmiş_goruntu = isaret_bul(goruntu)
                
                if isaretler:
                    hastaliklar = hastalik_analizi(isaretler, goruntu.shape)
                    sonuc_text = "Tespit edilen rahatsızlıklar:\n\n"
                    for hastalik in hastaliklar:
                        sonuc_text += f"• {hastalik}\n"
                else:
                    sonuc_text = "Herhangi bir + işareti tespit edilemedi."
                
                self.goruntu_goster(islenmiş_goruntu)
                self.analiz_sonuc_goster(sonuc_text, islenmiş_goruntu)
                
            except Exception as e:
                QMessageBox.warning(self, "Hata", f"Fotoğraf işlenirken bir hata oluştu: {str(e)}")
    
    def goruntu_goster(self, goruntu):
        h, w = goruntu.shape[:2]
        bytes_per_line = 3 * w
        q_img = QImage(goruntu.data, w, h, bytes_per_line, QImage.Format_RGB888).rgbSwapped()
        pixmap = QPixmap.fromImage(q_img)
        self.goruntu_label.setPixmap(pixmap.scaled(
            self.goruntu_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation   
        ))
    
    def closeEvent(self, event):
        if self.kamera is not None:
            self.kamera.release()
        event.accept()

def main():
    app = QApplication([])
    window = ElAnalizArayuzu()
    window.show()
    app.exec_()

if __name__ == "__main__":
    main()