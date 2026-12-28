@echo off
cd /d "%~dp0sitio"
start "" msedge http://127.0.0.1:8751
py -m http.server 8751 --bind 127.0.0.1
