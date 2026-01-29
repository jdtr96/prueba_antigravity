import requests

class ExternalAPIService:
    BASE_URL = "https://jsonplaceholder.typicode.com"

    def get_users(self):
        """
        Obtiene lista de usuarios desde una API externa de ejemplo.
        """
        try:
            response = requests.get(f"{self.BASE_URL}/users", timeout=5)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            # En producción, usar logging
            print(f"Error connecting to external API: {e}")
            return []
