#!/usr/bin/env python3
"""Converte i WAV in .at3 identici per struttura e dimensione a quelli che sostituiscono.

Usa atracdenc (https://github.com/dcherednik/atracdenc), un codificatore libero
da scaricare a parte. L'intestazione viene dal file originale del gioco, quindi
i file nuovi hanno lo stesso numero di blocchi e pesano uguale al byte.
"""
import argparse
import glob
import os
import struct
import subprocess
import tempfile

BLOCCO = 192  # byte per blocco: ATRAC3 a 66 kbps, 1024 campioni


def parti(d):
    o, r = 12, {}
    while o + 8 <= len(d):
        n = struct.unpack("<I", d[o + 4:o + 8])[0]
        r[d[o:o + 4]] = (o + 8, n)
        o += 8 + n + (n & 1)
    return r


def campioni(percorso):
    with open(percorso, "rb") as f:
        d = f.read()
    p = parti(d) if d[:4] == b"RIFF" else {}
    if b"fmt " not in p or struct.unpack_from("<HHI", d, p[b"fmt "][0]) != (1, 2, 44100) \
            or struct.unpack_from("<H", d, p[b"fmt "][0] + 14)[0] != 16:
        raise SystemExit(f"{percorso}: serve un WAV a 16 bit, 44100 Hz, stereo")
    o, n = p[b"data"]
    return d[o:o + n]


def codifica(programma, pcm, tmp):
    """Blocchi ATRAC3, senza il ritardo di 27 ms aggiunto dal codificatore."""
    pcm += b"\0" * (4 * 1024 * 4)
    a, b = os.path.join(tmp, "a.wav"), os.path.join(tmp, "b.at3")
    with open(a, "wb") as f:
        f.write(b"RIFF" + struct.pack("<I", 36 + len(pcm)) + b"WAVEfmt "
                + struct.pack("<IHHIIHH", 16, 1, 2, 44100, 176400, 4, 16)
                + b"data" + struct.pack("<I", len(pcm)) + pcm)
    subprocess.run([programma, "-e", "atrac3_lp4", "--nogaincontrol", "-i", a, "-o", b],
                   check=True, stdout=subprocess.DEVNULL)
    with open(b, "rb") as f:
        d = f.read()
    o, n = parti(d)[b"data"]
    return d[o + BLOCCO:o + n]


def componi(originale, blocchi):
    p = parti(originale)
    o = p[b"fmt "][0]
    if struct.unpack_from("<H", originale, o)[0] != 0x270 or struct.unpack_from("<H", originale, o + 12)[0] != BLOCCO:
        raise SystemExit("L'originale non e' in ATRAC3 a 66 kbps.")
    o, n = p[b"data"]
    return originale[:o] + blocchi[:n].ljust(n, b"\0") + originale[o + n:]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("wav", help="cartella con i WAV pronti")
    p.add_argument("originali", help="cartella con i .at3 originali del gioco")
    p.add_argument("uscita", help="cartella per i .at3 nuovi (diversa dagli originali)")
    p.add_argument("--atracdenc", default="atracdenc", help="percorso del programma atracdenc")
    a = p.parse_args()
    if os.path.abspath(a.originali) == os.path.abspath(a.uscita):
        raise SystemExit("Scegli una cartella di uscita diversa: gli originali non vanno toccati.")
    os.makedirs(a.uscita, exist_ok=True)
    fatti = 0
    with tempfile.TemporaryDirectory() as tmp:
        for w in sorted(glob.glob(os.path.join(glob.escape(a.wav), "*.wav"))):
            nome = os.path.splitext(os.path.basename(w))[0] + ".at3"
            with open(os.path.join(a.originali, nome), "rb") as f:
                originale = f.read()
            nuovo = componi(originale, codifica(a.atracdenc, campioni(w), tmp))
            with open(os.path.join(a.uscita, nome), "wb") as f:
                f.write(nuovo)
            fatti += 1
    print(f"{fatti} file .at3 creati in {a.uscita}")


if __name__ == "__main__":
    main()
