# Görsel Düzenleme

Python ile yazılmış masaüstü fotoğraf filtresi. Piksel hesabı için numpy, dosya işlemleri ve hazır filtreler için Pillow, arayüz için Tkinter kullanır.

## Özellikler

- **Renk:** gri, sepya, negatif, eşikleme, parlaklık (canlı kaydırıcı)
- **Detay:** bulanıklaştırma, keskinleştirme
- **Kenar bulma:** Pillow filtresi ve 3×3 konvolüsyonla yazılmış Sobel
- **Geometri:** döndürme, aynalama
- Yarı saydam damga, fotoğraf açma, sıfırlama ve kaydetme

## Kurulum ve çalıştırma (Windows)

```
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python main.py
```

Testler: `.venv\Scripts\python -m unittest`

## Yapı

| Dosya | Görevi |
|---|---|
| `main.py` | Uygulamayı başlatır |
| `src/core/islemler.py` | Filtreler |
| `src/gui/uygulama.py` | Tkinter arayüzü |
| `tests/test_islemler.py` | Filtre testleri |
| `Mini_Foto_Filtre_Rapor.pdf` | Ayrıntılı proje raporu |
