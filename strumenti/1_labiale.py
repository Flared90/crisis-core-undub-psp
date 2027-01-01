#!/usr/bin/env python3
"""Prende le animazioni giapponesi (labiale compreso) e le prepara per la versione europea.

I file delle due versioni hanno numeri diversi, perche' quella europea ne ha di
piu'. Qui si abbinano confrontando la sequenza delle dimensioni, poi si copia
l'animazione giapponese con il numero europeo, solo se ha gli stessi fotogrammi,
le stesse ossa e gli stessi comandi.
"""
import argparse
import collections
import difflib
import os
import struct

# Zona delle animazioni, con la numerazione giapponese
PRIMO, ULTIMO = 4210, 10084
COMANDO = 24  # byte per ogni comando in coda al file


def leggi_elenco(percorso):
    """Righe 'offset|dimensione|indice|nome' in esadecimale -> [(nome, dimensione, offset)]"""
    voci = []
    with open(percorso, encoding="latin1") as f:
        for riga in f:
            p = riga.split("|")
            if len(p) == 4:
                voci.append((p[3].strip(), int(p[1], 16), int(p[0], 16)))
    if not voci:
        raise SystemExit(f"{percorso}: elenco vuoto o in un formato non previsto")
    return voci


def abbina(jp, eu, primo=PRIMO, ultimo=ULTIMO):
    """Coppie (posizione giapponese, posizione europea) dei file che si corrispondono."""
    m = difflib.SequenceMatcher(None, [v[1] for v in jp], [v[1] for v in eu], autojunk=False)
    return [(i + q, k + q) for tipo, i, j, k, l in m.get_opcodes()
            if tipo != "delete" and tipo != "insert" and j - i == l - k
            for q in range(j - i) if primo <= i + q <= ultimo]


def intestazione(x):
    """(fotogrammi, ossa, comandi) se il file e' un'animazione, altrimenti None."""
    if len(x) < 44:
        return None
    h = struct.unpack_from("<4H7I", x)
    fine = struct.unpack_from("<I", x, 24)[0]
    if h[3] != 0xFFFF or not 36 <= fine <= len(x) or fine + COMANDO * h[2] != len(x):
        return None
    return h[:3]


def confronta(x, y):
    """Cosa fare con l'animazione giapponese x al posto di quella europea y."""
    if x == y:
        return "uguali"
    a, b = intestazione(x), intestazione(y)
    if a is None or b is None:
        return "non animazioni"
    if a[:2] != b[:2]:
        return "durata o ossa diverse"
    return "comandi diversi" if a[2] != b[2] else "copiate"


class Pacchetto:
    def __init__(self, pkg, elenco):
        self.voci = leggi_elenco(elenco)
        self.f = open(pkg, "rb")
        ultimo = max(v[1] + v[2] for v in self.voci)
        if ultimo > os.path.getsize(pkg):
            raise SystemExit(f"{elenco} non corrisponde a {pkg}: sono di due momenti diversi.")

    def __getitem__(self, i):
        _, dim, off = self.voci[i]
        self.f.seek(off)
        return self.f.read(dim)


def scrivi(cartella, nome, dati):
    os.makedirs(cartella, exist_ok=True)
    with open(os.path.join(cartella, nome), "wb") as f:
        f.write(dati)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("pkg_jp", help="discimg.pkg giapponese")
    p.add_argument("elenco_jp", help="DISCIMG.FSE-LBA.TXT giapponese")
    p.add_argument("pkg_eu", help="discimg.pkg europeo")
    p.add_argument("elenco_eu", help="DISCIMG.FSE-LBA.TXT europeo")
    p.add_argument("uscita", help="cartella per il risultato")
    a = p.parse_args()
    jp, eu = Pacchetto(a.pkg_jp, a.elenco_jp), Pacchetto(a.pkg_eu, a.elenco_eu)
    conta, elenco = collections.Counter(), []
    for i, k in abbina(jp.voci, eu.voci):
        x, y = jp[i], eu[k]
        esito = confronta(x, y)
        conta[esito] += 1
        if esito == "copiate":
            nome = eu.voci[k][0]
            scrivi(os.path.join(a.uscita, "FILE DA COPIARE"), nome, x)
            scrivi(os.path.join(a.uscita, "ORIGINALI EUROPEI"), nome, y)
            elenco.append(f"{jp.voci[i][0]} -> {nome}  ({len(y)} -> {len(x)})")
        elif esito != "uguali":
            elenco.append(f"{jp.voci[i][0]} -> {eu.voci[k][0]}  lasciata europea: {esito}")
    scrivi(a.uscita, "ELENCO.txt", "\r\n".join(elenco).encode())
    for esito, n in conta.most_common():
        print(f"{n:5} {esito}")


if __name__ == "__main__":
    main()
