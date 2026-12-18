"""ARAYÜZ: Tkinter penceresi. Filtre hesabı yapmaz, çekirdeği (F) çağırır.

Düzen:  üstte başlık + dosya butonları | solda araç paneli | sağda sahne (resim)
        sahnenin altında parlaklık kaydırıcısı ve damga | en altta durum çubuğu
"""
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

from PIL import Image, ImageTk

from src.core import islemler as F

ORNEK = Path(__file__).resolve().parents[2] / "ornek" / "ana_resim.jpg"
SAHNE = (680, 470)     # resim alanının sabit boyutu
EN_BUYUK = (650, 440)  # ekranda gösterilecek en büyük resim

# Kırmızı tema: bütün renkler burada, temayı değiştirmek için burayı düzenle
ZEMIN = "#1a0a0d"
PANEL = "#2a1015"
DUGME = "#451820"
VURGU = "#c62839"
PARLAK = "#e5485a"
YAZI = "#fff1f2"
SOLUK = "#d9a3aa"
FONT = "Segoe UI"


class Uygulama:
    def __init__(self, kok):
        self.kok = kok
        kok.title("Mini Foto Filtre")
        kok.configure(bg=ZEMIN)
        kok.resizable(False, False)

        self._baslik()
        self.durum = tk.Label(kok, bg=PANEL, fg=SOLUK, anchor="w", padx=14, pady=5,
                              font=(FONT, 9))
        self.durum.pack(side="bottom", fill="x")
        self._arac_paneli()
        self._sahne()

        self.dosya_yukle(ORNEK)

    # ------------------------------------------------ pencere parçaları
    def _buton(self, cerceve, metin, komut, renk=DUGME, uzeri=VURGU, **ek):
        """Temaya uygun buton üretir; fare üzerine gelince rengi açılır."""
        b = tk.Button(cerceve, text=metin, command=komut, bg=renk, fg=YAZI,
                      activebackground=PARLAK, activeforeground=YAZI, relief="flat",
                      bd=0, cursor="hand2", font=(FONT, 9), pady=6, **ek)
        b.bind("<Enter>", lambda olay: b.config(bg=uzeri))
        b.bind("<Leave>", lambda olay: b.config(bg=renk))
        return b

    def _baslik(self):
        serit = tk.Frame(self.kok, bg=VURGU)
        serit.pack(side="top", fill="x")
        tk.Label(serit, text="Mini Foto Filtre", bg=VURGU, fg=YAZI,
                 font=(FONT, 15, "bold")).pack(side="left", padx=14, pady=10)
        # side="right" olduğu için sondan başa doğru dizilir
        for metin, komut in (("Kaydet", self.kaydet), ("Sıfırla", self.sifirla),
                             ("Fotoğraf Aç", self.ac)):
            self._buton(serit, metin, komut, renk="#9c1c2b", uzeri=ZEMIN,
                        width=12).pack(side="right", padx=(0, 10))

    def _arac_paneli(self):
        panel = tk.Frame(self.kok, bg=PANEL)
        panel.pack(side="left", fill="y")
        self._grup(panel, "RENK", [
            ("Gri", lambda: self.uygula(F.gri)),
            ("Sepya", lambda: self.uygula(F.sepya)),
            ("Negatif", lambda: self.uygula(F.negatif)),
            ("Eşikle", lambda: self.uygula(lambda d: F.esik(d, 128))),
            ("Parlak +", lambda: self.uygula(lambda d: F.parlaklik(d, 40))),
            ("Karart −", lambda: self.uygula(lambda d: F.parlaklik(d, -40))),
        ])
        self._grup(panel, "DETAY", [
            ("Bulanık", lambda: self.uygula(lambda d: F.bulanik(d, 3))),
            ("Keskinleştir", lambda: self.uygula(F.keskinlestir)),
        ])
        self._grup(panel, "KENAR BULMA", [
            ("Kenar", lambda: self.uygula(F.kenar)),
            ("Kenar (Sobel)", lambda: self.uygula(F.sobel)),
        ])
        self._grup(panel, "GEOMETRİ", [
            ("Döndür", lambda: self.uygula(F.dondur)),
            ("Aynala", lambda: self.uygula(F.aynala)),
        ])

    def _grup(self, panel, ad, butonlar):
        """Başlıklı buton grubu: butonları iki sütunlu ızgaraya dizer."""
        tk.Label(panel, text=ad, bg=PANEL, fg=PARLAK, anchor="w",
                 font=(FONT, 9, "bold")).pack(fill="x", padx=14, pady=(14, 3))
        izgara = tk.Frame(panel, bg=PANEL)
        izgara.pack(padx=11)
        for sira, (metin, komut) in enumerate(butonlar):
            self._buton(izgara, metin, komut, width=13).grid(
                row=sira // 2, column=sira % 2, padx=3, pady=3)

    def _sahne(self):
        sag = tk.Frame(self.kok, bg=ZEMIN)
        sag.pack(side="left", padx=16, pady=14)

        # Sabit boyutlu çerçeve: resim dönünce ya da değişince pencere oynamaz
        cerceve = tk.Frame(sag, bg="#100507", width=SAHNE[0], height=SAHNE[1],
                           highlightthickness=1, highlightbackground=VURGU)
        cerceve.pack_propagate(False)
        cerceve.pack()
        self.resim_etiketi = tk.Label(cerceve, bg="#100507")
        self.resim_etiketi.pack(expand=True)

        alt = tk.Frame(sag, bg=ZEMIN)
        alt.pack(fill="x", pady=(10, 0))
        tk.Label(alt, text="Parlaklık", bg=ZEMIN, fg=SOLUK,
                 font=(FONT, 9)).pack(side="left", padx=(0, 8))
        self.kaydirici = tk.Scale(alt, from_=-100, to=100, orient="horizontal",
                                  length=240, command=self.kaydir, bg=VURGU, fg=YAZI,
                                  activebackground=PARLAK, troughcolor=DUGME,
                                  highlightthickness=0, bd=0, sliderrelief="flat",
                                  showvalue=False)
        self.kaydirici.pack(side="left")
        self.kaydirici_degeri = tk.Label(alt, text="0", bg=ZEMIN, fg=YAZI, width=5,
                                         font=(FONT, 9, "bold"))
        self.kaydirici_degeri.pack(side="left")

        self._buton(alt, "Damga Ekle", self.damgala, renk=VURGU, uzeri=PARLAK,
                    width=12).pack(side="right")
        self.damga_metni = tk.Entry(alt, width=20, bg=DUGME, fg=YAZI, font=(FONT, 10),
                                    insertbackground=YAZI, relief="flat")
        self.damga_metni.insert(0, "© Adınız")
        self.damga_metni.pack(side="right", padx=8, ipady=5)

    # ------------------------------------------------ görüntü durumu
    # orijinal : açılan fotoğraf, hiç değişmez (Sıfırla buna döner)
    # taban    : son filtreli hâl, kaydırıcı hep bunun üzerine hesaplar
    # dizi     : ekranda görünen hâl (taban + kaydırıcı), Kaydet bunu yazar
    def goster(self):
        im = Image.fromarray(self.dizi)
        im.thumbnail(EN_BUYUK)  # sadece ekrandaki kopya küçülür, self.dizi tam boy kalır
        self.tk_resim = ImageTk.PhotoImage(im)  # self'te saklanmazsa resim kaybolur!
        self.resim_etiketi.config(image=self.tk_resim)

    def _yeni_taban(self, dizi):
        self.dizi = self.taban = dizi
        self.kaydirici.set(0)
        self.goster()

    def uygula(self, fn):
        self._yeni_taban(fn(self.dizi))

    # ------------------------------------------------ olaylar
    def damgala(self):
        metin = self.damga_metni.get().strip()
        if metin:
            self.uygula(lambda d: F.damga(d, metin))

    def kaydir(self, deger):
        self.dizi = F.parlaklik(self.taban, int(deger))
        self.kaydirici_degeri.config(text=deger)
        self.goster()

    def sifirla(self):
        self._yeni_taban(self.orijinal.copy())

    def dosya_yukle(self, yol):
        try:
            self.orijinal = F.yukle(yol)
        except OSError as hata:  # dosya yok ya da resim değil
            messagebox.showerror("Açılamadı", str(hata))
            return
        self.sifirla()
        yukseklik, genislik = self.orijinal.shape[:2]
        self.durum.config(text=f"Açıldı: {Path(yol).name}  ·  {genislik}×{yukseklik} piksel")

    def ac(self):
        yol = filedialog.askopenfilename(
            filetypes=[("Fotoğraflar", "*.png *.jpg *.jpeg *.bmp *.webp"), ("Tümü", "*.*")])
        if yol:
            self.dosya_yukle(yol)

    def kaydet(self):
        yol = filedialog.asksaveasfilename(
            defaultextension=".png", filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg")])
        if not yol:
            return
        try:
            F.kaydet(self.dizi, yol)
        except (OSError, ValueError) as hata:  # yazılamadı ya da bilinmeyen uzantı
            messagebox.showerror("Kaydedilemedi", str(hata))
            return
        self.durum.config(text=f"Kaydedildi: {Path(yol).name}")


def calistir():
    kok = tk.Tk()
    Uygulama(kok)   # pencereyi kur
    kok.mainloop()  # olay döngüsü: pencere kapanana kadar olayları dinler
