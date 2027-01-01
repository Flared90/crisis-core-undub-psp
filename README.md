# Crisis Core: Final Fantasy VII – Undub giapponese (PSP)

**Italiano** · [English](README.en.md)

Strumenti per completare l'undub della versione europea PSP di *Crisis Core: Final Fantasy VII*,
con **voci e labiale giapponesi** e **testi italiani**.

> ## ⚠️ Servono le tue copie originali
> Devi possedere **entrambe le versioni originali** del gioco per PSP:
>
> - la versione **europea**, che fa da base e fornisce i testi;
> - la versione **giapponese**, da cui si prendono voci e animazioni.
>
> I file vanno estratti dalle **tue** copie. Qui **non c'è nessun file del gioco** e nessun audio
> già pronto: solo programmi e istruzioni. Per favore non chiedere i file del gioco.

## Come è nato l'undub

Voci e filmati sono stati sostituiti **a mano**: ho separato audio e video di ogni filmato, scambiato
la traccia audio con quella giapponese e rimontato il tutto con **XviD4PSP**. Per orientarmi ho
studiato la versione americana e altri undub già esistenti, fra cui quello spagnolo: grazie a chi li
ha realizzati.

Gli strumenti di questo repository sono arrivati dopo, per completare labiale e scene mute.

## Cosa risolve

| Problema | Soluzione | Strumento |
|---|---|---|
| Le voci sono giapponesi, ma la bocca segue l'inglese | Animazioni giapponesi al posto di quelle europee | `1_labiale.py` |
| All'inizio la telefonata fra Zack e Angeal è muta: in giapponese non è doppiata | Voci sintetiche, messe a tempo sulla bocca | `2_voci_a_tempo.py` |
| Le voci nuove vanno nel formato del gioco | `.at3` grandi quanto gli originali | `3_converti_at3.py` |

## I file del gioco

- **`discimg.pkg`** contiene tutti i file del gioco, **`discimg.fse`** dice dove si trovano.
- **`DISCIMG.FSE-LBA.TXT`** è l'elenco che crea lo strumento con cui estrai il pacchetto, con righe
  come questa:

  ```
  00001000|00013200|0000000C|file000001.unk
  ```

- I file `.unk` da 4210 a 10084 della versione giapponese sono le animazioni.
- I file `.at3` sono le voci.

Per estrarre e ricreare `discimg.pkg` e la ISO usa gli strumenti che preferisci: qui non sono inclusi.

## Cosa serve

- Python 3.8 o più recente.
- Solo per le voci: [numpy](https://numpy.org), [ffmpeg](https://ffmpeg.org),
  [VOICEVOX](https://voicevox.hiroshiba.jp) e
  [atracdenc](https://github.com/dcherednik/atracdenc).

---

## 1. Labiale giapponese

La versione europea ha più file di quella giapponese, quindi i numeri non coincidono: il file 5015
giapponese, per esempio, è il 5381 europeo. Il programma li abbina da solo e copia un'animazione
solo se ha **gli stessi fotogrammi, le stesse ossa e gli stessi comandi**. Le altre restano europee.

```
python strumenti\1_labiale.py JP\discimg.pkg JP\DISCIMG.FSE-LBA.TXT EU\discimg.pkg EU\DISCIMG.FSE-LBA.TXT labiale
```

Ogni elenco deve corrispondere al suo pacchetto: se hai già ricreato `discimg.pkg`, usa l'elenco nuovo.

Nella cartella `labiale` trovi:

- **`FILE DA COPIARE`**: 793 animazioni, da mettere al posto di quelle europee prima di ricreare
  `discimg.pkg`;
- **`ORIGINALI EUROPEI`**: gli stessi file prima della modifica, per tornare indietro;
- **`ELENCO.txt`**: quale file giapponese è finito in quale europeo.

## 2. Voci per le scene mute

Sono 15 file, da `file000064.at3` a `file000078.at3`.

**In VOICEVOX:**

1. Apri un progetto nuovo.
2. Dal menu ファイル scegli テキスト読み込み e carica `strumenti/battute_voicevox.txt`: contiene le
   17 frasi, ognuna con il suo personaggio.
3. Seleziona le frasi di Zack e porta 抑揚 (intonazione) a **1,40**. Quelle di Angeal restano a 1,00.
4. Dal menu ファイル scegli 音声書き出し ed esporta tutto in una cartella vuota, per esempio `voci`.

**Poi mettile a tempo:**

```
python strumenti\2_voci_a_tempo.py voci wav
```

Il programma posiziona ogni frase dove si muove la bocca, accorcia le pause troppo lunghe e aggiunge
l'effetto telefono ad Angeal. Non cambiare l'ordine dei file esportati: è così che riconosce le frasi.

Testi e tempi sono in `strumenti/battute.json`. Se vuoi cambiare una frase, modificala anche in
`battute_voicevox.txt`.

Le frasi sono **adattate dai sottotitoli**, non prese dal gioco, e sono accorciate per entrare nei
movimenti della bocca.

## 3. Conversione in AT3

Metti i 15 `.at3` originali in una cartella, per esempio `originali`, poi:

```
python strumenti\3_converti_at3.py wav originali at3 --atracdenc C:\percorso\atracdenc.exe
```

I file nuovi sono in ATRAC3, 44.100 Hz, stereo, 66 kbps, e **pesano esattamente quanto gli originali**.
Vanno copiati al posto di quelli vecchi prima di ricreare `discimg.pkg`.

---

## Da sapere

- Restano mute anche le voci da `file000538.at3` a `file000543.at3`, non ancora trattate.
- Alcune animazioni giapponesi sono più grandi. Il labiale è stato provato dall'autore, ma se una
  scena si blocca rimetti il suo file da `ORIGINALI EUROPEI`.
- Le prove automatiche usano file inventati: `python -m unittest discover test`

## Crediti

- Voci sintetiche: **VOICEVOX:黒沢冴白** (Zack) e **VOICEVOX:青山龍星** (Angeal). Se pubblichi un video
  o un audio con queste voci, riporta i crediti e controlla le condizioni d'uso dei due personaggi.
- Codificatore ATRAC3: [atracdenc](https://github.com/dcherednik/atracdenc) di dcherednik.

## Note legali

Progetto amatoriale e gratuito, non affiliato né approvato da Square Enix. *Final Fantasy* e tutti i
contenuti del gioco appartengono ai rispettivi proprietari.
