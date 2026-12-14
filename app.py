"""NS Spell desktop prototype."""

import ctypes
import re
import sys
import tkinter as tk
from ctypes import wintypes
from pathlib import Path
from tkinter import font, ttk
from unicodedata import normalize

from spellchecker import SpellChecker
from engine import fm_to_unicode, sinhala_suggestions

ASSETS = Path(__file__).resolve().parent
CREDIT = "Develop by :Nimantha Sandaruwan Udagedara\nNS U Host\n070 20 28 208"


class SpellApp:
    def __init__(self, root):
        self.root = root
        self.english = SpellChecker(distance=1)
        self.sinhala = set((ASSETS / "sinhala.txt").read_text(encoding="utf-8").splitlines())
        self.mode = tk.StringVar(value="English")
        self.word = tk.StringVar()
        self.popup = None
        self.popup_timer = None
        self.hotkey = None
        root.title("NS Spell")
        root.geometry("480x325")
        root.minsize(420, 310)
        self.icon = tk.PhotoImage(file=ASSETS / "icon.png")
        root.iconphoto(True, self.icon)
        body = ttk.Frame(root, padding=22)
        body.pack(fill="both", expand=True)
        ttk.Label(body, text="NS Spell", font=("Segoe UI", 23, "bold")).pack(anchor="w")
        ttk.Label(body, text="Offline spelling check").pack(anchor="w", pady=(0, 12))
        ttk.Combobox(body, state="readonly", textvariable=self.mode,
                     values=("English", "FM Abhaya")).pack(fill="x")
        entry = ttk.Entry(body, textvariable=self.word)
        entry.pack(fill="x", pady=8)
        entry.bind("<Return>", self.check_entry)
        entry.bind("<space>", self.check_entry)
        ttk.Button(body, text="Check word", command=lambda: self.check(self.word.get())).pack(anchor="w")
        ttk.Label(body, textvariable=self.make_hotkey_hint()).pack(anchor="w", pady=10)
        ttk.Label(body, text=CREDIT, justify="left").pack(anchor="w")
        root.protocol("WM_DELETE_WINDOW", self.close)

    def check_entry(self, event):
        self.check(self.word.get())
        return "break"

    def make_hotkey_hint(self):
        hint = tk.StringVar(value="Paste or type a single word above.")
        if sys.platform == "win32":
            user32 = ctypes.windll.user32
            modifiers = 0x4000 | 0x0002 | 0x0001  # no repeat, Control, Alt
            if user32.RegisterHotKey(None, 1, modifiers, ord("K")):
                self.hotkey = user32
                self.root.after(80, self.poll_hotkey)
                hint.set("Copy a word in any app, then press Ctrl+Alt+K.")
            else:
                hint.set("Ctrl+Alt+K is in use. Paste the word above.")
        return hint

    def poll_hotkey(self):
        message = wintypes.MSG()
        if self.hotkey.PeekMessageW(ctypes.byref(message), None, 0x0312, 0x0312, 1):
            try:
                self.check(self.root.clipboard_get())
            except tk.TclError:
                self.show("Copy a text word first.", [])
        self.root.after(80, self.poll_hotkey)

    def check(self, raw):
        raw = raw.strip()
        if not raw or len(raw) > 64 or any(character.isspace() for character in raw):
            self.show("Enter or copy one word (up to 64 characters).", [])
            return
        fm = self.mode.get() == "FM Abhaya"
        if fm:
            word = normalize("NFC", fm_to_unicode(raw))
            if not re.fullmatch(r"[\u0d80-\u0dff\u200d]+", word):
                self.show("This FM sequence could not be converted.", [])
                return
            found, suggestions = sinhala_suggestions(word, self.sinhala)
        else:
            if not re.fullmatch(r"[a-zA-Z]+(?:['’][a-zA-Z]+)?", raw):
                self.show("Enter a single English word.", [])
                return
            word = raw.lower().replace("’", "'")
            found = word in self.english
            candidates = [] if found else self.english.candidates(word) or []
            ranked = sorted(candidates, key=lambda value: (-self.english[value], value))
            suggestions = [(self.match_case(raw, value), self.match_case(raw, value))
                           for value in ranked[:5]]
        status = f"Found in dictionary: {word}" if found else f"Not in dictionary: {word}"
        self.show(status, suggestions, fm)

    @staticmethod
    def match_case(source, candidate):
        if source.isupper():
            return candidate.upper()
        if source.istitle():
            return candidate.capitalize()
        return candidate

    def show(self, title, suggestions, fm=False):
        self.dismiss_popup()
        popup = self.popup = tk.Toplevel(self.root, takefocus=False)
        popup.withdraw()
        popup.overrideredirect(True)
        popup.attributes("-topmost", True)
        panel = ttk.Frame(popup, padding=12, relief="solid")
        panel.pack(fill="both", expand=True)
        ttk.Label(panel, text=title, wraplength=330).pack(anchor="w")
        families = font.families(self.root) if fm else ()
        fm_family = next((name for name in families
                          if name.lower().replace(" ", "") == "fmabhaya"), None)
        for label, payload in suggestions:
            button = ttk.Button(panel, text="Copy " + label,
                                command=lambda value=payload: self.copy(value))
            button.pack(fill="x", pady=(4, 0))
            if fm_family:
                ttk.Label(panel, text=payload, font=(fm_family, 16)).pack(anchor="w")
        ttk.Button(panel, text="Dismiss", command=self.dismiss_popup).pack(anchor="e", pady=(6, 0))
        popup.update_idletasks()
        width = popup.winfo_reqwidth()
        height = popup.winfo_reqheight()
        area = wintypes.RECT()
        right, bottom = popup.winfo_screenwidth(), popup.winfo_screenheight()
        if sys.platform == "win32":
            user32 = ctypes.windll.user32
            if user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(area), 0):
                right, bottom = area.right, area.bottom
            # Mark the wrapper window nonactivating before it is shown.
            user32.GetParent.restype = wintypes.HWND
            hwnd = user32.GetParent(wintypes.HWND(popup.winfo_id())) or popup.winfo_id()
            hwnd = wintypes.HWND(hwnd)
            style = user32.GetWindowLongW(hwnd, -20)
            user32.SetWindowLongW(hwnd, -20, style | 0x08000000)
        popup.geometry(f"+{max(0, right - width - 18)}+{max(0, bottom - height - 18)}")
        popup.deiconify()
        self.popup_timer = self.root.after(12000, self.dismiss_popup)

    def copy(self, text):
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.dismiss_popup()

    def dismiss_popup(self):
        if self.popup_timer is not None:
            self.root.after_cancel(self.popup_timer)
            self.popup_timer = None
        if self.popup is not None:
            self.popup.destroy()
            self.popup = None

    def close(self):
        if self.hotkey:
            self.hotkey.UnregisterHotKey(None, 1)
        self.root.destroy()


if __name__ == "__main__":
    screen = tk.Tk()
    SpellApp(screen)
    screen.mainloop()
