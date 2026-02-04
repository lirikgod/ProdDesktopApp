import requests
import mimetypes
import os
from typing import List, Dict, Optional, Any, Tuple

class ShopClient:
    def __init__(self, base_url: str = "http://localhost:8080"):
        self.base_url = base_url.rstrip('/')
        self.token = None

    def set_token(self, token: str):
        self.token = token

    def _get_headers(self) -> Dict[str, str]:
        headers = {}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    # --- Auth ---
    def login(self, email, password) -> Optional[Dict[str, Any]]:
        url = f"{self.base_url}/auth/login"
        payload = {"email": email, "password": password}
        try:
            resp = requests.post(url, json=payload, timeout=5)
            resp.raise_for_status()
            data = resp.json() # Expect {token: "...", user: {...}}
            if "token" in data:
                self.set_token(data["token"])
            return data
        except requests.RequestException as e:
            print(f"Login failed: {e}")
            return None

    def register(self, email, password, first_name, last_name) -> bool:
        url = f"{self.base_url}/auth/register"
        payload = {
            "email": email,
            "password": password,
            "first_name": first_name,
            "last_name": last_name
        }
        try:
            resp = requests.post(url, json=payload, timeout=5)
            resp.raise_for_status()
            return True
        except requests.RequestException as e:
            print(f"Registration failed: {e}")
            return False

    # --- Public Data ---
    def get_categories(self) -> List[Dict[str, Any]]:
        try:
            response = requests.get(f"{self.base_url}/categories", timeout=5)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching categories: {e}")
            return []

    def get_products(self, search_query: str = "", sort_mode: str = "", category_id: Optional[int] = None) -> List[Dict[str, Any]]:
        params = {}
        if search_query:
            params['q'] = search_query
        if sort_mode:
            params['sort'] = sort_mode
        if category_id is not None:
            params['category_id'] = category_id

        try:
            response = requests.get(f"{self.base_url}/products", params=params, timeout=5)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching products: {e}")
            return []

    def get_product_image(self, product_id: int) -> Optional[bytes]:
        try:
            response = requests.get(f"{self.base_url}/products/{product_id}/image", timeout=10)
            if response.status_code == 200:
                return response.content
            return None
        except requests.RequestException:
            return None

    # --- Protected (Admin) ---
    def create_product(self, title: str, description: str, price: float, stock: int, category_id: int, image_path: Optional[str] = None) -> bool:
        url = f"{self.base_url}/admin/products"
        
        data = {
            "title": title,
            "description": description,
            "price": str(price),
            "stock_quantity": str(stock),
            "category_id": str(category_id)
        }
        
        try:
            if image_path and os.path.exists(image_path):
                mime_type, _ = mimetypes.guess_type(image_path)
                if mime_type is None:
                    mime_type = 'application/octet-stream'
                
                with open(image_path, 'rb') as img_file:
                    files = {'image': (os.path.basename(image_path), img_file, mime_type)}
                    # Note: requests sets Content-Type to multipart/form-data automatically when 'files' is present
                    resp = requests.post(url, data=data, files=files, headers=self._get_headers(), timeout=10)
            else:
                 resp = requests.post(url, data=data, headers=self._get_headers(), timeout=10)
                 
            resp.raise_for_status()
            return True
        except Exception as e:
            print(f"Create product failed: {e}")
            return False

    def update_product(self, product_id: int, title: str, description: str, price: float, stock: int, category_id: int, image_path: Optional[str] = None) -> bool:
        url = f"{self.base_url}/admin/products/{product_id}"
        
        data = {
            "title": title,
            "description": description,
            "price": str(price),
            "stock_quantity": str(stock),
            "category_id": str(category_id)
        }

        try:
            if image_path and os.path.exists(image_path):
                mime_type, _ = mimetypes.guess_type(image_path)
                if mime_type is None:
                    mime_type = 'application/octet-stream'
                
                with open(image_path, 'rb') as img_file:
                    files = {'image': (os.path.basename(image_path), img_file, mime_type)}
                    resp = requests.put(url, data=data, files=files, headers=self._get_headers(), timeout=10)
            else:
                # No new image, just data
                resp = requests.put(url, data=data, headers=self._get_headers(), timeout=10)
            
            resp.raise_for_status()
            return True
        except Exception as e:
            print(f"Update product failed: {e}")
            return False

    def delete_product(self, product_id: int) -> bool:
        url = f"{self.base_url}/admin/products/{product_id}"
        try:
            resp = requests.delete(url, headers=self._get_headers(), timeout=5)
            resp.raise_for_status()
            return True
        except requests.RequestException as e:
            print(f"Delete product failed: {e}")
            return False

    # --- Categories (Admin) ---
    def create_category(self, name: str, parent_id: Optional[int] = None) -> bool:
        url = f"{self.base_url}/admin/categories"
        payload = {"name": name}
        if parent_id is not None:
            payload["parent_id"] = parent_id
        try:
            resp = requests.post(url, json=payload, headers=self._get_headers(), timeout=5)
            resp.raise_for_status()
            return True
        except requests.RequestException as e:
            print(f"Create category failed: {e}")
            return False

    def update_category(self, cat_id: int, name: str, parent_id: Optional[int] = None) -> bool:
        url = f"{self.base_url}/admin/categories/{cat_id}"
        payload = {"name": name}
        if parent_id is not None:
            payload["parent_id"] = parent_id
        try:
            resp = requests.put(url, json=payload, headers=self._get_headers(), timeout=5)
            resp.raise_for_status()
            return True
        except requests.RequestException as e:
            print(f"Update category failed: {e}")
            return False

    def delete_category(self, cat_id: int) -> bool:
        url = f"{self.base_url}/admin/categories/{cat_id}"
        try:
            resp = requests.delete(url, headers=self._get_headers(), timeout=5)
            resp.raise_for_status()
            return True
        except requests.RequestException as e:
            print(f"Delete category failed: {e}")
            return False

    # --- Cart & Orders (User) ---
    def get_cart(self) -> Optional[Dict[str, Any]]:
        try:
            resp = requests.get(f"{self.base_url}/cart", headers=self._get_headers(), timeout=5)
            resp.raise_for_status()
            return resp.json()
        except requests.RequestException:
            return None

    def add_to_cart(self, product_id: int, quantity: int = 1) -> bool:
        url = f"{self.base_url}/cart/items"
        payload = {"product_id": product_id, "quantity": quantity}
        try:
            resp = requests.post(url, json=payload, headers=self._get_headers(), timeout=5)
            resp.raise_for_status()
            return True
        except requests.RequestException as e:
            print(f"Add to cart failed: {e}")
            return False
            
    def remove_from_cart(self, item_id: int) -> bool:
        url = f"{self.base_url}/cart/items/{item_id}"
        try:
            resp = requests.delete(url, headers=self._get_headers(), timeout=5)
            resp.raise_for_status()
            return True
        except requests.RequestException as e:
            print(f"Remove from cart failed: {e}")
            return False

    def checkout(self) -> Optional[int]:
        url = f"{self.base_url}/cart/checkout"
        try:
            resp = requests.post(url, headers=self._get_headers(), timeout=10)
            resp.raise_for_status()
            data = resp.json()
            return data.get("order_id")
        except requests.RequestException as e:
            print(f"Checkout failed: {e}")
            return None

    def get_orders(self) -> List[Dict[str, Any]]:
        try:
            resp = requests.get(f"{self.base_url}/orders", headers=self._get_headers(), timeout=5)
            resp.raise_for_status()
            return resp.json()
        except requests.RequestException as e:
            print(f"Get orders failed: {e}")
            return []
