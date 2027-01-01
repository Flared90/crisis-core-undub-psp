# Crisis Core: Final Fantasy VII – Japanese undub (PSP)

[Italiano](README.md) · **English**

Tools to complete the undub of the European PSP version of *Crisis Core: Final Fantasy VII*, with
**Japanese voices and lip sync** and **Italian text**.

> ## ⚠️ You need your own original copies
> You must own **both original versions** of the game for PSP:
>
> - the **European** version, which is the base and provides the text;
> - the **Japanese** version, which provides the voices and animations.
>
> The files must be extracted from **your own** copies. There are **no game files** here and no
> ready-made audio: only programs and instructions. Please do not ask for the game files.

## How the undub was made

Voices and movies were replaced **by hand**: I split the audio and video of each movie, swapped the
audio track with the Japanese one and put everything back together with **XviD4PSP**. To find my way I
studied the US version and other existing undubs, including the Spanish one: thanks to the people who
made them.

The tools in this repository came later, to complete the lip sync and the silent scenes.

## What it solves

| Problem | Solution | Tool |
|---|---|---|
| The voices are Japanese, but the mouths follow the English dub | Japanese animations in place of the European ones | `1_labiale.py` |
| The opening phone call between Zack and Angeal is silent: it is not voiced in Japanese | Synthetic voices, timed to the mouth movements | `2_voci_a_tempo.py` |
| The new voices must be in the game's format | `.at3` files exactly as large as the originals | `3_converti_at3.py` |

The programs and their messages are in Italian; the steps below tell you what to expect.

## The game files

- **`discimg.pkg`** contains all the game files, and **`discimg.fse`** says where they are.
- **`DISCIMG.FSE-LBA.TXT`** is the list created by the tool you use to extract the package, with
  lines like this one:

  ```
  00001000|00013200|0000000C|file000001.unk
  ```

- The `.unk` files from 4210 to 10084 of the Japanese version are the animations.
- The `.at3` files are the voices.

Use any tools you like to extract and rebuild `discimg.pkg` and the ISO: they are not included here.

## Requirements

- Python 3.8 or later.
- For the voices only: [numpy](https://numpy.org), [ffmpeg](https://ffmpeg.org),
  [VOICEVOX](https://voicevox.hiroshiba.jp) and
  [atracdenc](https://github.com/dcherednik/atracdenc).

---

## 1. Japanese lip sync

The European version has more files than the Japanese one, so the numbers do not match: Japanese file
5015, for example, is European file 5381. The program matches them by itself and copies an animation
only if it has **the same frames, the same bones and the same commands**. The others stay European.

```
python strumenti\1_labiale.py JP\discimg.pkg JP\DISCIMG.FSE-LBA.TXT EU\discimg.pkg EU\DISCIMG.FSE-LBA.TXT labiale
```

Each list must belong to its own package: if you have already rebuilt `discimg.pkg`, use the new list.

In the `labiale` folder you will find:

- **`FILE DA COPIARE`** (files to copy): 793 animations, to put in place of the European ones before
  rebuilding `discimg.pkg`;
- **`ORIGINALI EUROPEI`** (European originals): the same files before the change, in case you want to
  go back;
- **`ELENCO.txt`** (list): which Japanese file became which European one.

## 2. Voices for the silent scenes

There are 15 files, from `file000064.at3` to `file000078.at3`.

**In VOICEVOX:**

1. Open a new project.
2. From the ファイル (File) menu choose テキスト読み込み (Import text) and load
   `strumenti/battute_voicevox.txt`: it contains the 17 lines, each with its character.
3. Select Zack's lines and set 抑揚 (intonation) to **1.40**. Angeal's lines stay at 1.00.
4. From the ファイル menu choose 音声書き出し (Export audio) and export everything to an empty folder,
   for example `voci`.

**Then time them:**

```
python strumenti\2_voci_a_tempo.py voci wav
```

The program places each line where the mouth moves, shortens pauses that are too long and adds the
phone effect to Angeal. Do not change the order of the exported files: that is how it recognises the
lines.

The lines and timings are in `strumenti/battute.json`. If you change a line, change it in
`battute_voicevox.txt` too.

The lines are **adapted from the subtitles**, not taken from the game, and are shortened to fit the
mouth movements.

## 3. Converting to AT3

Put the 15 original `.at3` files in a folder, for example `originali`, then:

```
python strumenti\3_converti_at3.py wav originali at3 --atracdenc C:\path\to\atracdenc.exe
```

The new files are ATRAC3, 44,100 Hz, stereo, 66 kbps, and **exactly the same size as the originals**.
Copy them over the old ones before rebuilding `discimg.pkg`.

---

## Good to know

- The voices from `file000538.at3` to `file000543.at3` are also silent and have not been done yet.
- Some Japanese animations are larger. The author has tested the lip sync in game, but if a scene
  freezes, put its file back from `ORIGINALI EUROPEI`.
- The automatic tests use made-up files: `python -m unittest discover test`

## Credits

- Synthetic voices: **VOICEVOX:黒沢冴白** (Zack) and **VOICEVOX:青山龍星** (Angeal). If you publish a
  video or audio with these voices, include the credits and check the terms of use of both characters.
- ATRAC3 encoder: [atracdenc](https://github.com/dcherednik/atracdenc) by dcherednik.

## Legal notes

Free, non-profit fan project, not affiliated with or endorsed by Square Enix. *Final Fantasy* and all
game content belong to their respective owners.
