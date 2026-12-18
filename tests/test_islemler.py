"""Çekirdek testleri. Çalıştır: python -m unittest"""
import tempfile
import unittest
from pathlib import Path

import numpy as np

from src.core import islemler as F

ORNEK = Path(__file__).resolve().parents[1] / "ornek" / "manzara.png"


def tek_piksel(r, g, b):
    return np.array([[[r, g, b]]], dtype=np.uint8)


class Testler(unittest.TestCase):
    def setUp(self):
        self.d = F.yukle(ORNEK)

    def test_butun_filtreler_gecerli_goruntu_dondurur(self):
        once = self.d.copy()
        for fn in (F.gri, F.negatif, F.esik, F.sepya, F.bulanik, F.kenar, F.sobel,
                   F.keskinlestir, F.damga, F.aynala, lambda d: F.parlaklik(d, 40)):
            s = fn(self.d)
            self.assertEqual((s.shape, s.dtype), (self.d.shape, np.uint8))
            self.assertFalse(np.array_equal(s, once))
        np.testing.assert_array_equal(self.d, once)  # girdi bozulmamalı

    def test_slayttaki_sayilar(self):
        self.assertEqual(F.gri(tek_piksel(255, 214, 60))[0, 0, 0], 208)  # 208.7, aşağı kesilir
        self.assertEqual(F.negatif(tek_piksel(255, 214, 60))[0, 0].tolist(), [0, 41, 195])
        self.assertEqual(int((F.esik(self.d)[:, :, 0] == 255).sum()), 55140)

    def test_parlaklik_tasmaz(self):
        self.assertEqual(F.parlaklik(tek_piksel(220, 0, 10), 60)[0, 0].tolist(), [255, 60, 70])
        self.assertEqual(F.parlaklik(tek_piksel(220, 0, 10), -60)[0, 0].tolist(), [160, 0, 0])

    def test_geometri(self):
        self.assertEqual(F.dondur(self.d).shape, (320, 240, 3))
        x = self.d
        for _ in range(4):
            x = F.dondur(x)
        np.testing.assert_array_equal(x, self.d)
        np.testing.assert_array_equal(F.aynala(F.aynala(self.d)), self.d)

    def test_konvolusyon_dort_donguyle_ayni(self):
        """Hızlı sürüm, tanımın birebir karşılığı olan yavaş sürümle aynı olmalı."""
        k = np.random.default_rng(0).integers(0, 256, (12, 15))
        p = np.pad(k, 1, mode="edge")
        for c in (F.SOBEL_X, F.SOBEL_Y):
            beklenen = np.zeros(k.shape)
            for y in range(12):
                for x in range(15):
                    for i in range(3):
                        for j in range(3):
                            beklenen[y, x] += c[i, j] * p[y + i, x + j]
            np.testing.assert_array_equal(F.konvolusyon(k, c), beklenen)

    def test_sobel_sadece_kenarda_yanar(self):
        d = np.zeros((6, 6, 3), dtype=np.uint8)
        d[:, 3:] = 50  # sol siyah, sağ gri: 2 ve 3. sütun arasında dikey kenar
        self.assertEqual(F.sobel(d)[2, :, 0].tolist(), [0, 0, 200, 200, 0, 0])

    def test_kaydet_yukle(self):
        with tempfile.TemporaryDirectory() as k:
            F.kaydet(self.d, f"{k}/a.png")
            np.testing.assert_array_equal(F.yukle(f"{k}/a.png"), self.d)


if __name__ == "__main__":
    unittest.main()
