# Shop Admin Desktop Client

A modern Desktop GUI client for the Shop Management System, built with **Python** and **PyQt6**.
Allows Administrators to manage products/categories and Customers to browse/purchase items.

## 🚀 Features

*   **Role-Based Access**:
    *   **Admin**: Manage Products (CRUD), Manage Categories, View Store as User.
    *   **Customer**: Browse Products (Grid View), Search/Filter, Cart Management, Order History.
*   **Modern UI**: Responsive Grid Layout, Tabbed Interface.
*   **Secure Auth**: JWT Authentication with the Backend.
*   **Cross-Platform**: Runs on Windows, Linux, macOS.

## 📋 Prerequisites

*   **Python 3.10+** installed.
*   **Shop Backend** running on `http://localhost:8080`.

## 🛠️ Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/yourusername/shop-desktop-client.git
    cd shop-desktop-client
    ```

2.  **Create a virtual environment (Recommended):**
    *   *Linux/macOS:*
        ```bash
        python3 -m venv .venv
        source .venv/bin/activate
        ```
    *   *Windows:*
        ```bash
        python -m venv .venv
        .venv\Scripts\activate
        ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

## ▶️ Running the App

Ensure your backend is running, then execute:

```bash
python main.py
```

## 📦 Building Standalone Executable (.exe)

You can compile the application into a single executable file that requires no Python installation to run.

### Windows
Double-click `build.bat` or run:
```cmd
build.bat
```
The output file `shop_admin.exe` will be in the `dist/` folder.

### Linux / macOS
Run the build script:
```bash
sh build.sh
```
The executable `shop_admin` will be in the `dist/` folder.

## 🔑 Login Credentials (Default Backend)

If using the default seed data from the backend:

*   **Admin**: `admin@shop.com` / `secret` (or `hashed_secret` logic)
    *   *Note:* You may need to create a user and manually promote to role_id=1 in DB if using a fresh DB.
*   **Customer**: Register a new account via the "Register" tab.

## ❓ Troubleshooting

*   **Connection Refused**: Ensure the Go Backend is running on port 8080.
*   **Images not loading**: Ensure the backend has access to the image data or that you uploaded images when creating products.
*   **"Edit" button missing**: Ensure you are logged in with an Admin account.

## 📂 Project Structure

*   `main.py`: Entry point. Handles app lifecycle and re-login loop.
*   `gui.py`: All GUI definitions (Windows, Dialogs, Widgets).
*   `client.py`: API Client handling HTTP requests to the backend.
*   `requirements.txt`: Python dependencies.
