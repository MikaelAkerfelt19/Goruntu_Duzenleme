"""ÇEKİRDEK: saf görüntü işlemleri.

Kural: her filtre bir numpy dizisi alır, yeni bir numpy dizisi döndürür.
Dizinin biçimi (yükseklik, genişlik, 3), değerleri 0-255 (uint8).
Bu dosya pencere/buton bilmez; bu yüzden tek başına test edilebilir.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


# ---------------------------------------------------------------- dosya
def yukle(yol: str) -> np.ndarray:
    """Dosyadan oku, RGB'ye çevir, numpy dizisi döndür."""
    return np.array(Image.open(yol).convert("RGB"))


def kaydet(d: np.ndarray, yol: str) -> None:
    """numpy dizisini dosyaya yaz."""
    Image.fromarray(d.astype(np.uint8)).save(yol)


# ---------------------------------------------------------------- renk
def gri(d: np.ndarray) -> np.ndarray:
    """Ağırlıklı ortalama: göz yeşili en çok, maviyi en az görür."""
    g = 0.299 * d[:, :, 0] + 0.587 * d[:, :, 1] + 0.114 * d[:, :, 2]
    g = g.astype(np.uint8)
    return np.stack([g, g, g], axis=2)  # ekran 3 kanal bekler


def parlaklik(d: np.ndarray, miktar: int) -> np.ndarray:
    """Her piksele 'miktar' ekle. int16 taşmayı önler, clip 0-255'e sıkıştırır."""
    sonuc = d.astype(np.int16) + miktar
    return np.clip(sonuc, 0, 255).astype(np.uint8)


def negatif(d: np.ndarray) -> np.ndarray:
    """Her değeri 255'ten çıkar: siyah beyaz olur, renkler tersine döner."""
    return (255 - d).astype(np.uint8)


def esik(d: np.ndarray, t: int = 128) -> np.ndarray:
    """Gri değeri t ve üzeriyse BEYAZ, değilse SİYAH."""
    g = gri(d)[:, :, 0]
    bw = np.where(g >= t, 255, 0).astype(np.uint8)
    return np.stack([bw, bw, bw], axis=2)


def sepya(d: np.ndarray) -> np.ndarray:
    """Eski fotoğraf tonu: her yeni kanal, üç eski kanalın ağırlıklı toplamı."""
    r, g, b = d[:, :, 0], d[:, :, 1], d[:, :, 2]
    yr = 0.393 * r + 0.769 * g + 0.189 * b
    yg = 0.349 * r + 0.686 * g + 0.168 * b
    yb = 0.272 * r + 0.534 * g + 0.131 * b
    out = np.stack([yr, yg, yb], axis=2)
    return np.clip(out, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- hazır Pillow filtreleri
def bulanik(d: np.ndarray, yaricap: float = 3) -> np.ndarray:
    """Gauss bulanıklığı: her piksel komşularının ortalamasına kayar."""
    im = Image.fromarray(d).filter(ImageFilter.GaussianBlur(yaricap))
    return np.array(im)


def kenar(d: np.ndarray) -> np.ndarray:
    """Pillow'un hazır kenar bulma filtresi (FIND_EDGES)."""
    im = Image.fromarray(d).convert("L").filter(ImageFilter.FIND_EDGES)
    k = np.array(im).astype(np.uint8)
    return np.stack([k, k, k], axis=2)


def keskinlestir(d: np.ndarray) -> np.ndarray:
    """Bulanığın tersi: komşu pikseller arasındaki farkı artırır."""
    im = Image.fromarray(d).filter(ImageFilter.SHARPEN)
    return np.array(im)


# ---------------------------------------------------------------- konvolüsyon ile kenar bulma (Sobel)
SOBEL_X = np.array([[-1, 0, 1],
                    [-2, 0, 2],
                    [-1, 0, 1]])   # sağ - sol farkı: DİKEY kenarları yakalar

SOBEL_Y = np.array([[-1, -2, -1],
                    [ 0,  0,  0],
                    [ 1,  2,  1]])  # alt - üst farkı: YATAY kenarları yakalar


def konvolusyon(kanal: np.ndarray, cekirdek: np.ndarray) -> np.ndarray:
    """3x3 çekirdeği tek kanallı (yükseklik, genişlik) görüntüde gezdir.

    Her piksel için: 9 komşuyu çekirdekteki 9 ağırlıkla çarp, topla.
    Pikselleri tek tek dolaşmak yerine 9 komşu konumunu dolaşırız; her turda
    numpy bütün görüntünün o komşusunu tek seferde çarpıp toplar.
    Sonuç eksi ya da 255'ten büyük olabilir, o yüzden float döner.
    """
    yukseklik, genislik = kanal.shape
    # Kenardaki piksellerin de komşusu olsun: görüntünün çevresine 1 piksel kopyala
    dolgulu = np.pad(kanal.astype(np.float64), 1, mode="edge")
    toplam = np.zeros((yukseklik, genislik))
    for i in range(3):
        for j in range(3):
            komsu = dolgulu[i:i + yukseklik, j:j + genislik]
            toplam += cekirdek[i, j] * komsu
    return toplam


def sobel(d: np.ndarray) -> np.ndarray:
    """Sobel kenar bulma: yatay ve dikey değişimi ölç, Pisagor ile birleştir."""
    g = gri(d)[:, :, 0]
    gx = konvolusyon(g, SOBEL_X)
    gy = konvolusyon(g, SOBEL_Y)
    siddet = np.sqrt(gx ** 2 + gy ** 2)
    k = np.clip(siddet, 0, 255).astype(np.uint8)
    return np.stack([k, k, k], axis=2)


# ---------------------------------------------------------------- damga
def _yazi_tipi(boyut: int):
    try:
        return ImageFont.truetype("arialbd.ttf", boyut)
    except OSError:  # Arial yoksa Pillow'un kendi yazı tipi
        return ImageFont.load_default(boyut)


def damga(d: np.ndarray, metin: str = "© Foto Filtre") -> np.ndarray:
    """Sağ alt köşeye yarı saydam şerit üzerinde yazı bas."""
    im = Image.fromarray(d).convert("RGBA")
    # 1) ayrı, tamamen şeffaf bir katman (4. sayı alpha: 0 = görünmez)
    katman = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ciz = ImageDraw.Draw(katman)
    # 2) yazının kaplayacağı yeri ölç, köşeye yerleştir
    boyut = max(12, im.height // 12)
    font = _yazi_tipi(boyut)
    sol, ust, sag, alt = ciz.textbbox((0, 0), metin, font=font)
    pay = boyut // 3
    x = im.width - (sag - sol) - 3 * pay
    y = im.height - (alt - ust) - 3 * pay
    ciz.rectangle([x - pay, y - pay, x + sag - sol + pay, y + alt - ust + pay],
                  fill=(0, 0, 0, 110))
    ciz.text((x - sol, y - ust), metin, font=font, fill=(255, 255, 255, 235))
    # 3) iki katmanı üst üste bindir
    return np.array(Image.alpha_composite(im, katman).convert("RGB"))


# ---------------------------------------------------------------- geometri
def dondur(d: np.ndarray) -> np.ndarray:
    """90° saat yönünde döndür: değerler değil, piksellerin YERİ değişir."""
    return np.rot90(d, k=-1).copy()


def aynala(d: np.ndarray) -> np.ndarray:
    """Yatay aynala: her satır ters çevrilir (sağ <-> sol)."""
    return np.fliplr(d).copy()
