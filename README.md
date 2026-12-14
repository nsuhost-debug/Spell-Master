# NS Spell

Offline Windows spelling prototype for English and a limited FM Abhaya profile.

Develop by :Nimantha Sandaruwan Udagedara  
NS U Host  
070 20 28 208

## Run

On Windows with Python 3.12 installed, run:

```powershell
python -m pip install -r requirements.txt
python app.py
```

Choose English or FM Abhaya. Type or paste a word and press Enter.
In Word, Photoshop, or another app, select a word, copy it with Ctrl+C,
then press Ctrl+Alt+K. The app checks the clipboard only when the shortcut
is pressed. Click a suggestion to copy it. Set the target font to FM Abhaya
before pasting FM text. If FM Abhaya is installed, the popup also shows a
preview in that font.

## Windows executable

Put these files at the root of a GitHub repository. The Windows build workflow
builds NS-Spell.exe on a push or manual run. When it succeeds, download
NS-Spell-Windows from the run's Artifacts section. Extract the ZIP and run
NS-Spell-Setup.exe to install for your Windows user. Open NS Spell from the
Start menu. The artifact also contains the portable NS-Spell.exe.

## Prototype coverage

English uses pyspellchecker's offline frequency dictionary. Sinhala uses the
small starter list in sinhala.txt. SinSpell is not bundled. FM Abhaya mapping
covers a limited set of legacy sequences and is not a full conversion table.
Bamini and Isiwara are not included in this version. There is no global typing
listener, automatic replacement, or font detection. The workflow requires
network access to install dependencies. The app checks words offline.

Run the codec checks with `python -m unittest -v`.
