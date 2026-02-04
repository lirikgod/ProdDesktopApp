:: Install dependencies
pip install -r requirements.txt

:: Build the executable
:: --noconfirm: Replace output directory without asking
:: --onefile: Bundle everything into a single file
:: --windowed: Do not show a console window (GUI only)
:: --name "shop_admin": Name the executable shop_admin.exe
pyinstaller --noconfirm --onefile --windowed --name "shop_admin" main.py

:: Pause to see output
pause
