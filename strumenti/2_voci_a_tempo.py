#!/usr/bin/env python3
"""Mette a tempo le voci create con VOICEVOX e le salva con il nome dei file del gioco.

Ogni frase ha un inizio e una fine (in battute.json), presi dal movimento della
bocca. Se la voce e' piu' lunga si accorciano prima le pause, e solo dopo si
cambia di poco la velocita'. Alla voce al telefono si aggiunge l'effetto cornetta.

Servono numpy e ffmpeg.
"""
import argparse
import glob
import json
import os
import subprocess
import tempfile
import wave

import numpy as np

AL_TELEFONO = {"Angeal"}
FREQ = 44100


def leggi(p):
    with wave.open(p) as w:
        if w.getsampwidth() != 2:
            raise SystemExit(f"{p}: serve un WAV a 16 bit")
        x = np.frombuffer(w.readframes(-1), "<i2").astype(float) / 32768
        if w.getnchannels() > 1:
            x = x.reshape(-1, w.getnchannels()).mean(1)
        return x, w.getframerate()


def scrivi(p, x, freq, canali=1):
    with wave.open(p, "wb") as w:
        w.setnchannels(canali)
        w.setsampwidth(2)
        w.setframerate(freq)
        w.writeframes(np.repeat((np.clip(x, -1, 1) * 32767).astype("<i2"), canali).tobytes())


def parlato(x):
    e = np.convolve(np.abs(x), np.ones(240) / 240, "same")
    return e > e.max() * .015


def senza_silenzi(x):
    i = np.where(parlato(x))[0]
    return x[max(0, i[0] - 240):i[-1] + 480]


def accorcia_pause(x, freq, massimo):
    out, n, limite = [], 0, int(massimo * freq)
    for a, b in zip(x, parlato(x)):
        n = 0 if b else n + 1
        if n <= limite:
            out.append(a)
    return np.array(out)


def volume(x):
    return x / np.sqrt((x[parlato(x)] ** 2).mean())


def telefono(x):
    f = np.fft.rfftfreq(len(x), 1 / FREQ)
    filtro = 1 / (1 + (320 / np.maximum(f, 1)) ** 8) / (1 + (f / 3400) ** 8)
    x = np.fft.irfft(np.fft.rfft(x) * filtro, len(x))
    return volume(np.tanh(x / np.abs(x).max() * 1.6))


def velocita(x, freq, t, tmp):
    a, b = os.path.join(tmp, "a.wav"), os.path.join(tmp, "b.wav")
    scrivi(a, x, freq)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-af",
                    f"aresample={FREQ},atempo={t:.4f}", b], check=True)
    return leggi(b)[0]


def main():
    qui = os.path.dirname(os.path.abspath(__file__))
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("voci", help="cartella con i WAV esportati da VOICEVOX")
    p.add_argument("uscita", help="cartella per i WAV pronti")
    p.add_argument("--battute", default=os.path.join(qui, "battute.json"))
    a = p.parse_args()
    with open(a.battute, encoding="utf-8") as f:
        battute = json.load(f)
    # VOICEVOX esporta anche le righe vuote del progetto: quelle si saltano
    voci = []
    for f in sorted(glob.glob(os.path.join(glob.escape(a.voci), "*.wav"))):
        x, freq = leggi(f)
        if len(x) and np.abs(x).max() > .01:
            voci.append((x, freq))
    servono = sum(len(b["frasi"]) for b in battute)
    if len(voci) != servono:
        raise SystemExit(f"Servono {servono} voci, nella cartella ce ne sono {len(voci)}.")
    os.makedirs(a.uscita, exist_ok=True)
    voci = iter(voci)
    with tempfile.TemporaryDirectory() as tmp:
        for b in battute:
            n, tel = int(b["durata"] * FREQ), b["personaggio"] in AL_TELEFONO
            y = np.zeros(n + FREQ)
            for frase in b["frasi"]:
                x, freq = next(voci)
                x, spazio = senza_silenzi(x), frase["fine"] - frase["inizio"]
                if len(x) / freq > spazio * 1.08:
                    for pausa in (.2, .14, .09, .06):
                        z = accorcia_pause(x, freq, pausa)
                        if len(z) / freq <= spazio * 1.08:
                            break
                    x = z
                t = min(1.3, max(.93 if tel else .87, len(x) / freq / spazio))
                x = volume(velocita(x, freq, t, tmp))
                i = int(frase["inizio"] * FREQ)
                y[i:i + len(x)] += x[:len(y) - i]
                if i + len(x) > n + FREQ * .03:
                    print(f"  ATTENZIONE {b['file']}: '{frase['testo']}' e' troppo lunga e viene tagliata")
            y = (telefono(y) if tel else y)[:n] * .16
            y *= min(1, .95 / np.abs(y).max())
            y[-300:] *= np.linspace(1, 0, 300)
            scrivi(os.path.join(a.uscita, b["file"] + ".wav"), y, FREQ, 2)
    print(f"{len(battute)} file pronti in {a.uscita}")


if __name__ == "__main__":
    main()
