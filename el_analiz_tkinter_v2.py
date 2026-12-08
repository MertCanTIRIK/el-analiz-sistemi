import cv2
import numpy as np
import os
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import threading

# El fotoğrafı yaklaşık oranlar (x, y) - (0-1 arası)
organ_konumlari = [
    {"isim": "Sinirler", "koordinat": (0.10, 0.08)},
    {"isim": "Gözler", "koordinat": (0.25, 0.08)},
    {"isim": "Kulaklar", "koordinat": (0.40, 0.08)},
    {"isim": "Orta içkulak denge", "koordinat": (0.55, 0.08)},
    {"isim": "Akciğerler", "koordinat": (0.70, 0.08)},
    {"isim": "Omur", "koordinat": (0.85, 0.08)},
    {"isim": "Kalp", "koordinat": (0.50, 0.30)},
    {"isim": "Dil", "koordinat": (0.20, 0.20)},
    {"isim": "Diller", "koordinat": (0.80, 0.20)},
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
                                    isaretler.append({"tip": "hac", "konum": (cx, cy)})
                                    cv2.circle(sonuc_goruntu, (cx, cy), 15, (0, 0, 255), 2)
                                    cv2.line(sonuc_goruntu, (cx-8, cy), (cx+8, cy), (0, 0, 255), 2)
                                    cv2.line(sonuc_goruntu, (cx, cy-8), (cx, cy+8), (0, 0, 255), 2)
                                    cv2.drawContours(sonuc_goruntu, [kontur], -1, (0, 0, 255), 2)
                                    cv2.putText(sonuc_goruntu, f"{len(isaretler)}:hac", 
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
                mesafe = np.sqrt((x-mx)*2 + (y-my)*2)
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
            bolge = "Sinirler"
            hastaliklar.append(f"İşaret {i} ({bolge}): Periferik nöropati, sinir sıkışması, nevralji")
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
        elif i == 8:
            bolge = "Dil"
            hastaliklar.append(f"İşaret {i} ({bolge}): Tat bozuklukları, dil iltihabı")
        elif i == 9:
            bolge = "Diller"
            hastaliklar.append(f"İşaret {i} ({bolge}): Konuşma bozuklukları")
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

class SonucDialog(tk.Toplevel):
    def __init__(self, parent, sonuc_text):
        super().__init__(parent)
        self.title("Analiz Sonuçları")
        self.geometry("800x600")
        self.minsize(800, 600)
        
        # Tam ekran yapma
        self.state('zoomed')
        
        # Tema renkleri
        self.bg_color = "#1e3d59"  # Koyu mavi
        self.panel_bg = "#2b5d87"  # Orta mavi
        self.text_color = "#f5f0e1"  # Krem
        self.highlight_color = "#ff6e40"  # Turuncu
        self.button_color = "#ffc13b"  # Sarı
        self.button_hover = "#ffb20f"  # Koyu sarı
        
        # Pencere stili
        self.configure(bg=self.bg_color)
        
        # Ana düzen
        main_frame = tk.Frame(self, bg=self.bg_color, padx=40, pady=40)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Başlık
        title_label = tk.Label(
            main_frame, 
            text="Analiz Sonuçları", 
            font=("Segoe UI", 24, "bold"),
            bg=self.bg_color,
            fg=self.highlight_color,
            pady=10
        )
        title_label.pack(pady=(0, 20))
        
        # Kaydırılabilir alan
        scroll_frame = tk.Frame(main_frame, bg=self.bg_color)
        scroll_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Scrollbar
        scrollbar = tk.Scrollbar(scroll_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Sonuç metni için metin alanı
        self.sonuc_text = tk.Text(
            scroll_frame,
            wrap=tk.WORD,
            font=("Segoe UI", 14),
            bg=self.panel_bg,
            fg=self.text_color,
            padx=20,
            pady=20,
            relief=tk.FLAT,
            highlightthickness=1,
            highlightbackground=self.panel_bg,
            highlightcolor=self.panel_bg
        )
        self.sonuc_text.pack(fill=tk.BOTH, expand=True)
        self.sonuc_text.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.sonuc_text.yview)
        
        # Sonuçları madde madde ayırma ve formatlama
        sonuclar = sonuc_text.split("\n")
        for i, sonuc in enumerate(sonuclar, 1):
            if sonuc.strip():  # Boş satırları atla
                # Madde başlığı
                self.sonuc_text.insert(tk.END, f"Madde {i})\n", "baslik")
                self.sonuc_text.insert(tk.END, f"{sonuc}\n\n", "icerik")
        
        # Metin stilleri
        self.sonuc_text.tag_configure("baslik", font=("Segoe UI", 18, "bold"), foreground=self.highlight_color)
        self.sonuc_text.tag_configure("icerik", font=("Segoe UI", 14), foreground=self.text_color)
        
        # Salt okunur yap
        self.sonuc_text.config(state=tk.DISABLED)
        
        # Kapat butonu
        kapat_button = tk.Button(
            main_frame,
            text="Kapat",
            font=("Segoe UI", 12, "bold"),
            bg=self.button_color,
            fg="#000000",
            activebackground=self.button_hover,
            activeforeground="#000000",
            relief=tk.FLAT,
            borderwidth=0,
            padx=20,
            pady=10,
            width=15,
            command=self.destroy
        )
        kapat_button.pack(pady=(0, 20))
        
        # Hover efekti
        kapat_button.bind("<Enter>", lambda e: kapat_button.config(bg=self.button_hover))
        kapat_button.bind("<Leave>", lambda e: kapat_button.config(bg=self.button_color))
        
        # Pencereyi ortala
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
        
        # Odakla
        self.focus_set()
        self.grab_set()
        self.wait_window()

class ElAnalizUygulamasi:
    def __init__(self, root):
        self.root = root
        self.root.title("El Analiz Programı")
        self.root.geometry("900x800")
        self.root.minsize(900, 800)
        
        # Tema renkleri
        self.bg_color = "#1e3d59"  # Koyu mavi
        self.panel_bg = "#2b5d87"  # Orta mavi
        self.text_color = "#f5f0e1"  # Krem
        self.highlight_color = "#ff6e40"  # Turuncu
        self.button_color = "#ffc13b"  # Sarı
        self.button_hover = "#ffb20f"  # Koyu sarı
        self.border_color = "#173753"  # Daha koyu mavi
        
        # Tema ayarları
        self.root.configure(bg=self.bg_color)
        
        # Ana düzen - orijinal ile aynı kenar boşlukları
        self.main_frame = tk.Frame(self.root, bg=self.bg_color, padx=20, pady=20)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Başlık - orijinal ile aynı boyut ve stil
        self.baslik_frame = tk.Frame(
            self.main_frame, 
            bg=self.panel_bg, 
            highlightbackground=self.border_color,
            highlightthickness=2,
            padx=20, 
            pady=20
        )
        self.baslik_frame.pack(fill=tk.X, pady=(0, 20))
        
        self.baslik_label = tk.Label(
            self.baslik_frame,
            text="El Analiz Sistemi",
            font=("Segoe UI", 36, "bold"),
            bg=self.panel_bg,
            fg=self.highlight_color,
            padx=20,
            pady=20
        )
        self.baslik_label.pack(fill=tk.X)
        
        # Görüntü alanı - orijinal ile aynı boyut
        self.goruntu_frame = tk.Frame(
            self.main_frame,
            bg=self.panel_bg,
            highlightbackground=self.border_color,
            highlightthickness=2,
            padx=10,
            pady=10
        )
        self.goruntu_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        self.goruntu_label = tk.Label(
            self.goruntu_frame,
            bg=self.panel_bg,
            width=640,
            height=480
        )
        self.goruntu_label.pack(fill=tk.BOTH, expand=True)
        
        # Buton çerçevesi - orijinal ile aynı yerleşim
        self.buton_frame = tk.Frame(
            self.main_frame, 
            bg=self.panel_bg, 
            padx=15, 
            pady=15,
            highlightbackground=self.border_color,
            highlightthickness=1
        )
        self.buton_frame.pack(fill=tk.X)
        
        # Butonlar - orijinal ile aynı yerleşim
        self.kamera_button = tk.Button(
            self.buton_frame,
            text="📷 Kamera ile Analiz",
            font=("Segoe UI", 12, "bold"),
            bg=self.button_color,
            fg="#000000",
            activebackground=self.button_hover,
            activeforeground="#000000",
            relief=tk.FLAT,
            borderwidth=0,
            padx=15,
            pady=12,
            command=self.kamera_analiz
        )
        self.kamera_button.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        self.fotograf_button = tk.Button(
            self.buton_frame,
            text="🖼 Fotoğraf ile Analiz",
            font=("Segoe UI", 12, "bold"),
            bg=self.button_color,
            fg="#000000",
            activebackground=self.button_hover,
            activeforeground="#000000",
            relief=tk.FLAT,
            borderwidth=0,
            padx=15,
            pady=12,
            command=self.fotograf_analiz
        )
        self.fotograf_button.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        self.cikis_button = tk.Button(
            self.buton_frame,
            text="❌ Çıkış",
            font=("Segoe UI", 12, "bold"),
            bg=self.button_color,
            fg="#000000",
            activebackground=self.button_hover,
            activeforeground="#000000",
            relief=tk.FLAT,
            borderwidth=0,
            padx=15,
            pady=12,
            command=self.root.destroy
        )
        self.cikis_button.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        # Hover efektleri
        for button in [self.kamera_button, self.fotograf_button, self.cikis_button]:
            button.bind("<Enter>", lambda e, b=button: b.config(bg=self.button_hover))
            button.bind("<Leave>", lambda e, b=button: b.config(bg=self.button_color))
        
        # Kamera değişkenleri
        self.kamera = None
        self.kamera_acik = False
        self.kamera_thread = None
        self.kamera_durdur = False
        
        # Sonuç değişkeni
        self.sonuc_label = None
        
        # Pencereyi ortala
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        
        # Pencere kapatma olayı
        self.root.protocol("WM_DELETE_WINDOW", self.kapat)
    
    def kamera_analiz(self):
        if not self.kamera_acik:
            try:
                self.kamera = cv2.VideoCapture(0)
                if not self.kamera.isOpened():
                    messagebox.showerror("Hata", "Kamera açılamadı!")
                    return
                
                self.kamera_acik = True
                self.kamera_durdur = False
                self.kamera_button.config(text="Fotoğraf Çek")
                self.fotograf_button.config(state=tk.DISABLED)
                
                # Kamera görüntüsünü ayrı bir thread'de başlat
                self.kamera_thread = threading.Thread(target=self.kamera_guncelle)
                self.kamera_thread.daemon = True
                self.kamera_thread.start()
            except Exception as e:
                messagebox.showerror("Hata", f"Kamera başlatılırken bir hata oluştu: {str(e)}")
        else:
            # Fotoğraf çek
            ret, frame = self.kamera.read()
            if ret:
                frame = cv2.flip(frame, 1)  # Ayna görüntüsü
                isaretler, islenmiş_goruntu = isaret_bul(frame.copy())
                
                if isaretler:
                    hastaliklar = hastalik_analizi(isaretler, frame.shape)
                    sonuc_text = "Tespit edilen rahatsızlıklar:\n\n"
                    for hastalik in hastaliklar:
                        sonuc_text += f"• {hastalik}\n"
                else:
                    sonuc_text = "Herhangi bir haç işareti tespit edilemedi."
                
                self.goruntu_goster(islenmiş_goruntu)
                self.analiz_sonuc_goster(sonuc_text)
    
    def kamera_guncelle(self):
        while self.kamera_acik and not self.kamera_durdur:
            ret, frame = self.kamera.read()
            if ret:
                frame = cv2.flip(frame, 1)  # Ayna görüntüsü
                self.goruntu_goster(frame)
            
            # Kısa bir bekleme
            self.root.after(30)
    
    def fotograf_analiz(self):
        dosya_yolu = filedialog.askopenfilename(
            title="Fotoğraf Seç",
            filetypes=[("Resim Dosyaları", "*.png *.jpg *.jpeg *.bmp")]
        )
        
        if dosya_yolu:
            try:
                dosya_yolu = os.path.normpath(dosya_yolu)
                goruntu = cv2.imread(dosya_yolu)
                
                if goruntu is None:
                    messagebox.showerror("Hata", "Fotoğraf okunamadı! Lütfen başka bir fotoğraf deneyin.")
                    return
                
                # Boyut sınırlaması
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
                    sonuc_text = "Herhangi bir haç işareti tespit edilemedi."
                
                self.goruntu_goster(islenmiş_goruntu)
                self.analiz_sonuc_goster(sonuc_text)
                
            except Exception as e:
                messagebox.showerror("Hata", f"Fotoğraf işlenirken bir hata oluştu: {str(e)}")
    
    def goruntu_goster(self, goruntu):
        # OpenCV BGR formatından PIL RGB formatına dönüştür
        goruntu_rgb = cv2.cvtColor(goruntu, cv2.COLOR_BGR2RGB)
        
        # PIL Image'a dönüştür
        pil_img = Image.fromarray(goruntu_rgb)
        
        # Görüntü alanına sığdır
        w, h = self.goruntu_label.winfo_width(), self.goruntu_label.winfo_height()
        if w > 1 and h > 1:  # Geçerli boyutlar
            pil_img = self.resize_image(pil_img, w, h)
        
        # Tkinter PhotoImage'a dönüştür
        img_tk = ImageTk.PhotoImage(image=pil_img)
        
        # Görüntüyü göster ve referansı sakla
        self.goruntu_label.config(image=img_tk)
        self.goruntu_label.image = img_tk  # Referansı sakla
    
    def resize_image(self, img, target_width, target_height):
        # En-boy oranını koru
        img_width, img_height = img.size
        ratio = min(target_width/img_width, target_height/img_height)
        new_width = int(img_width * ratio)
        new_height = int(img_height * ratio)
        return img.resize((new_width, new_height), Image.LANCZOS)
    
    def analiz_sonuc_goster(self, sonuc_text):
        # Kamerayı durdur
        if self.kamera_acik:
            self.kamera_durdur = True
            self.kamera_acik = False
            self.kamera_button.config(text="📷 Kamera ile Analiz")
            self.fotograf_button.config(state=tk.NORMAL)
        
        # Sonuç gösterme onayı
        cevap = messagebox.askyesno(
            "Analiz Tamamlandı",
            "Analiz tamamlandı. Sonuçları görmek ister misiniz?"
        )
        
        if cevap:
            # Sonuç diyaloğunu göster
            SonucDialog(self.root, sonuc_text)
        else:
            if self.sonuc_label is None:
                self.sonuc_label = tk.Label(
                    text="Sonuçlar burada görüntülenecek",
                    bg=self.bg_color,
                    fg=self.text_color
                )
            self.goruntu_label.config(image="")
    
    def kapat(self):
        # Kamerayı kapat
        if self.kamera_acik:
            self.kamera_durdur = True
            self.kamera_acik = False
            if self.kamera is not None:
                self.kamera.release()
        
        # Pencereyi kapat
        self.root.destroy()

def main():
    root = tk.Tk()
    app = ElAnalizUygulamasi(root)
    root.mainloop()

if __name__ == "__main__":
    main()
