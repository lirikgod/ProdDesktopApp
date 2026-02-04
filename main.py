import sys
from PyQt6.QtWidgets import QApplication, QDialog
from gui import ShopMainWindow, AuthDialog
from client import ShopClient

def main():
    app = QApplication(sys.argv)
    client = ShopClient()

    while True:
        # Show Login
        # We create a new dialog instance each time
        auth_dialog = AuthDialog(client)
        if auth_dialog.exec() != QDialog.DialogCode.Accepted:
            break # User cancelled login -> Exit app
            
        # Login Success -> Show Main Window
        auth_data = auth_dialog.auth_data
        window = ShopMainWindow(auth_data, client)
        
        # Track logout state
        logout_requested = [False]
        
        def on_logout():
            logout_requested[0] = True
            # Window close is handled in gui.py's logout method
        
        window.logout_signal.connect(on_logout)
        window.show()
        
        # Run event loop for the main window
        app.exec()
        
        # After window closes, check if it was due to logout
        if not logout_requested[0]:
            break # Normal close -> Exit app

    sys.exit(0)

if __name__ == '__main__':
    main()