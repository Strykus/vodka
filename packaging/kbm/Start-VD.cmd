@echo off
set "LARP_MNK_BINDINGS=%~dp0bindings.ini"
set "LARP_PROMPTS=keys"
set "LARP_MOUSE_AXES=1"
rem optional (see README-KBM): release DLSS SR while Ray Reconstruction runs, for 8 GB cards
rem set "LARP_DLSS_KEEP_SR=0"
rem optional (see README-KBM): if textures still flicker on NVIDIA, the older workaround, a little slower
rem set "LARP_PROMOTE_BINDINGS=0"
start "" "%~dp0vodka-launcher.exe"
