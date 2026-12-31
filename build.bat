cd /d "%~dp0"
python -m pip install pandas numpy pyinstaller
python -m PyInstaller --noconfirm --onefile --windowed --icon app.ico --name BlockSurvivor app.py
copy /y app.ico dist
pause
