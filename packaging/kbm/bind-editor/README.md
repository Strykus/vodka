# Bind editor (offline)

`../Bind-Editor.html` is a single page that opens with a double click, with no install and no
network. It shows every action of the 0.7.7-KBM `bindings.ini` on a keyboard and mouse, by mode
(on foot, aiming, car, bikes, boat, aircraft, minigames, menus), with the key-cap icons of the
in-game prompts. Pick the set to start from (VODKA 0.7.7 standard or Custom, the layout this
release ships), or open your own `bindings.ini` (button or drag and drop). Click a key slot and
press the new key or mouse button: conflicts and mod hotkeys are flagged. **Download
bindings.ini** writes the file; **PNG picture** makes a one-page cheat sheet. Russian and English.

- `editor.html` is the page (the same source as the 0.8 editor; `@@...@@` marks what the build fills in).
- `build.py` writes `../Bind-Editor.html`: it takes the built-in defaults from `mnk.rs`, our
  `../bindings.ini`, and the icons from `icons/`.
- `gen_icons.py icons/` redraws the icons (Pillow, Liberation Sans Bold).

After changing the controls in `mnk.rs` or `bindings.ini`, run `python packaging/kbm/bind-editor/build.py`
and commit the new `Bind-Editor.html`. Update the aircraft rows in `editor.html` too if the
pilot-seat rules change.
