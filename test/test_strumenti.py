"""Prove con file inventati: nessun dato del gioco. Avvio: python -m unittest discover test"""
import importlib
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "strumenti"))
lab = importlib.import_module("1_labiale")
at3 = importlib.import_module("3_converti_at3")


def anim(fotogrammi, ossa, comandi, corpo):
    fine = 44 + len(corpo)
    h = struct.pack("<4H7I", fotogrammi, ossa, comandi, 0xFFFF, 0, 0, 0, 0, fine, 0, 0)
    h = h[:24] + struct.pack("<I", fine) + h[28:]
    return h.ljust(44, b"\0")[:44] + corpo + b"\1" * 24 * comandi


class Labiale(unittest.TestCase):
    def test_numeri_sfasati(self):
        jp = [(f"j{i}", d, 0) for i, d in enumerate((10, 20, 30, 41, 50, 60))]
        eu = [(f"e{i}", d, 0) for i, d in enumerate((10, 20, 77, 30, 40, 50, 60))]
        self.assertEqual(lab.abbina(jp, eu, 0, 99), [(0, 0), (1, 1), (2, 3), (3, 4), (4, 5), (5, 6)])

    def test_solo_animazioni_compatibili(self):
        a = anim(10, 5, 2, b"a" * 40)
        self.assertEqual(lab.confronta(anim(10, 5, 2, b"b" * 60), a), "copiate")
        self.assertEqual(lab.confronta(anim(11, 5, 2, b"b" * 60), a), "durata o ossa diverse")
        self.assertEqual(lab.confronta(anim(10, 5, 3, b"b" * 60), a), "comandi diversi")
        self.assertEqual(lab.confronta(a, a), "uguali")
        self.assertEqual(lab.confronta(b"x" * 60, a), "non animazioni")


class At3(unittest.TestCase):
    def test_stessa_dimensione_dell_originale(self):
        fmt = struct.pack("<HHIIHH", 0x270, 2, 44100, 8269, 192, 0) + b"\0" * 16
        o = (b"RIFF\0\0\0\0WAVEfmt " + struct.pack("<I", 32) + fmt + b"data" + struct.pack("<I", 384)
             + b"o" * 384 + b"fact" + struct.pack("<II", 4, 2048))
        for lunghezza in (100, 384, 1000):
            n = at3.componi(o, b"n" * lunghezza)
            self.assertEqual((len(n), n[:60], n[-12:]), (len(o), o[:60], o[-12:]))


if __name__ == "__main__":
    unittest.main()
