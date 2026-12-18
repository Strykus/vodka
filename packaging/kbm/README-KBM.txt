VODKA 0.7.7-KBM - keyboard & mouse fork, release of 18 Dec 2026
===============================================================
(Russian version: README-KBM-RU.txt)

What this is
------------
VODKA 0.7.7 (by skuza) with keyboard & mouse play added on top of its
bindings.ini virtual pad: mouse aim, keyboard driving and flying, mouse in
menus and on the map, and on-screen prompts that show your keyboard keys
and mouse buttons instead of Xbox buttons.
No game files, saves or mod menus are included. You need your own copy of
the game, exactly as for upstream VODKA.
Source code: https://github.com/Strykus/vodka (branch vodka-0.7.7-kbm,
tag v0.7.7-kbm.1). Licence: GPL-3.0-or-later, as VODKA.

Install
-------
1. Unpack this folder anywhere you can write to (NOT inside the game folder).
2. Run Start-VD.cmd. It opens vodka-launcher.exe with these settings:
     LARP_MNK_BINDINGS = bindings.ini   (the key layout)
     LARP_PROMPTS      = keys           (keyboard prompts)
     LARP_MOUSE_AXES   = 1              (mouse for stick-driven minigames)
3. In the launcher, point it at your own game folder and install the runtimes
   (D3D12, DLSS, etc.), the same way as upstream VODKA. For Reflex 2
   Frame Warp on an NVIDIA RTX card also install "RTX Reflex 2 Frame
   Warp" there (System -> Get Runtimes). Then press Play.
4. In the game's settings set the controller layout to Classic. bindings.ini
   names pad buttons as that layout uses them (FollowPadLayout = 0).

Already have a VODKA folder? Unpack VODKA-0.7.7-KBM-update.zip instead
and drag that folder onto Install-Update.cmd. It replaces only our files
(keeping each old one as *.before-077) and points the launcher at that
folder's vodka.exe and bindings.ini; graphics settings are not touched.

IMPORTANT: do not update VODKA from the launcher. The updater replaces
vodka.exe with the official one, which has no keyboard & mouse controls.
If it did update, copy vodka.exe from this archive back.

Files
-----
  vodka.exe                  the KBM build
  bindings.ini               the key layout (edit this)
  Bind-Editor.html           the bind editor: double-click it, no install and
                             no internet. See "Editing bindings.ini".
  bindings-vodka.ini         the original layout, for reference
  mandy-icons\keyboard.gfx   optional key-cap icon pack, NOT in the public
                             release. If you have it, keep it beside
                             vodka.exe; without it the prompts use VODKA's
                             own key caps.
  rs-camera.txt, rs-minigame.txt
                             when the mouse drives a minigame's stick
                             (pool cue, underwater cable turning)
  docs\kbm\*.png             keyboard pictures for every mode
                             (foot, aim, wheel, car, bicycle, boat, air,
                             parachute, lockpick, menu)

Keys (with the bindings.ini in this archive)
--------------------------------------------
On foot
  W A S D            move              Shift          LS (left stick click)
  Space              jump / A          LMB / RMB      fire / aim
  R                  reload / X        F              enter vehicle / Y
  E                  dive / RB         Q              LB
  C, Backspace       back / B          G              quick throw
  LAlt, Mouse5       switch shoulder   CapsLock, Mouse4  focus
  H, Mouse3          right stick click Tab, M         map
  Mouse wheel        next weapon       Esc            pause
  Arrows             D-pad; X = D-pad left, V = character select (hold)
  LCtrl              D-pad down
  I J K L            right stick from the keyboard
  hold RAlt          mouse = right stick (lockpick, pressure washer...)
  hold X (headphones on)  radio, W/S to choose

Car
  W / S              gas / brake       A / D          steer
  Space              handbrake         L              headlights
  LMB / RMB          drive-by fire / aim
  hold LAlt          vehicle / radio menu, W/S to choose
  Y                  cinematic camera  F              exit vehicle
  Shift              horn (LS)         LCtrl          D-pad down
  (LeanCars = 0 in bindings.ini keeps the lean to bikes, as before 0.7.0;
  remove that line for 0.7.0's Shift / Ctrl lean in cars too.)

FollowPadLayout = 0 (in bindings.ini): keys press exactly the pad buttons written
there, whatever controller layout the game is set to. Without it VODKA 0.7.0
re-maps them to the game's layout (e.g. jump would land on R).
In story scenes where the game briefly switches to the stock layout the keys
follow it: Shift still sprints, Space still jumps, C and R as usual. The
camera there turns with the normal mouse look.

Bicycle / motorbike
  Shift              lean forward      X or RCtrl     lean back
  RMB                boost / nitro on a motorbike or moped (BikeBoost)

Plane / helicopter
  W / S pitch, A / D roll, Q / E yaw
  LMB / RMB          throttle up / down (RT / LT)
  Space              fire, switch character (RB)   N / Enter   A
  G                  landing gear      mouse wheel    weapon
  hold X             vehicle menu: W / S section, Q / E radio station,
                     Space = A

Heavy equipment (excavator, bulldozer, crane, forklift, telehandler, Guardian TX2 tow truck)
  hold Shift / X     raise / lower the boom, blade, forks or hook
  tap Shift          horn / beacons
  The arm prompt there shows Shift over X. Other vehicles are unchanged
  (Shift = horn). The list of machines is ArmVehicles in bindings.ini.
Minigames
  Safe drill         only here LMB / RMB press the triggers gradually by themselves
                     (hold to push, let go to ease off); T turns that off
                     there. Elsewhere on foot T turns it on until the
                     moment ends. At the gym and everywhere but the drill
                     LMB / RMB press at once.
  Underwater cable   a click on "Hook" is a full press; turn the cable
                     left / right with the mouse.
  Car lockpick etc.  hold RAlt: mouse = right stick.
  Motel engine revs  (gas on W, wants a steady level) W raises the throttle
                     and it stays when let go; S lowers it; the mouse wheel
                     trims it by 2.5%. It resets after the minigame. Settings:
                     SoftThrottleRise / SoftThrottleFall (seconds),
                     SoftThrottleHold, SoftThrottle = none to turn it off.

Menus and map
  Mouse cursor and wheel work in menus and on the map.
  LMB on an item = select (A); off every item = RT.
  Space / Enter select, C / Backspace back, Q / E tabs.
  Middle mouse = right stick click (e.g. switch the description on a gun
  shop's stats page).

Hotkeys
  Ctrl+F5   force on-foot mode (turns off vehicle controls; press again to undo)
  F6        capture / release the mouse cursor
  F7        first-person view
  F8        camera auto-center: auto / off / on
  [ / ]     aim sensitivity - / +
  F9        FPS counter
  F10       settings (Controls page edits the bindings)

Editing bindings.ini
--------------------
Easiest: open Bind-Editor.html (a double click, any browser, works offline).
It shows every action on a keyboard and mouse by mode (on foot, aiming, car,
bikes, boat, aircraft, minigames, menus) and flags clashes. Click "Open
bindings.ini" (or drop the file on the page) to start from your own file, or
pick "Custom" (this release's layout) or "VODKA 0.7.7 standard". Click a key
slot, press the new key or mouse button, then "Download bindings.ini" and
replace the file beside vodka.exe with it. Russian and English.

bindings.ini is a plain text file: one "Name = Key" per line, several keys
separated by commas, "none" to unbind. Examples:
  Headlights = L
  A = Space, N, Enter
  Sprint = none
Mouse buttons are Mouse1 (left), Mouse2 (right), Mouse3 (middle), Mouse4,
Mouse5. Save the file while playing and it reloads, or change keys in-game
with F10 -> Controls. bindings-vodka.ini keeps the original layout if you
want to start over.

New in this release (18 Dec 2026)
---------------------------------
* Planes and helicopters: Space presses RB in the pilot seat (fire,
  switch character) while N / Enter keep A; holding X (the vehicle
  menu) gives Q / E back to LB / RB for the radio stations and Space
  back to A, and W / S choose the section. The prompts follow.
  Checked by build and tests; not yet tried in the game.
* Our bindings.ini: VehicleAutoCenter = off (F8 still cycles it).
* Flickering textures on NVIDIA (some clothing, licence plates and other
  decals blinking): includes the open upstream fixes skuza-oss/vodka#3894
  (subbon, based on #3213 by shiroaki193) and #3920 (Cheetostain). The
  first start translates shaders again once, so it loads longer. If the
  flicker stays, delete "rem " in front of the LARP_PROMOTE_BINDINGS line
  in Start-VD.cmd (the older workaround, a little slower) and tell us.
  Checked by build and tests; not yet tried in the game.

From the 17 Dec build
---------------------
* Rebased on VODKA 0.7.7.
* The launcher is custom too (vodka-launcher.exe). Do not update through
  the launcher: it would replace both it and vodka.exe with official ones.
* Launcher Settings -> "NVIDIA Reflex" tab:
    - NVIDIA Reflex;
    - Reflex 2 Frame Warp (experimental, NVIDIA RTX only). Needs
      dlss\nvngx_latewarp.dll: not in the public zip, the launcher
      installs it (System -> Get Runtimes, "RTX Reflex 2 Frame Warp").
      The reach slider caps how far a frame is shifted;
    - Frame Warp with Frame Generation: keeps Frame Warp on with DLSS FG.
      On by default; the LARP_FRAME_WARP_WITH_FG line in Start-VD.cmd is
      no longer needed;
    - Draw ahead (0-1, default 0.5): on top of 0.7.7's predictor, leads a
      turning mouse by this share of a frame. 0 = off. High values
      overshoot on sudden stops;
    - Input delay (0-10 ms): above 0, Draw ahead is not used.
* This build does NOT carry the extras that were on top of 0.7.3-KBM:
  the "6 GB VRAM" preset, half-resolution interface (LARP_UI_HALF) and
  ui-mods. LARP_DLSS_KEEP_SR=0 in Start-VD.cmd still works (releases
  DLSS SR while Ray Reconstruction runs).
