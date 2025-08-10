# utils/http_client.py
import urequests
import ujson
import utime

class HTTPClient:
    def __init__(self, base_url, auth_token=None):
        self.base_url = base_url
        self.auth_token = auth_token
        self.headers = {}
        if auth_token:
            self.headers['Authorization'] = f'Bearer {auth_token}'
        self.headers['Content-Type'] = 'application/json'

    def post(self, endpoint, data):
        url = self.base_url + endpoint if endpoint.startswith('/') else self.base_url + '/' + endpoint
        try:
            response = urequests.post(
                url,
                headers=self.headers,
                data=ujson.dumps(data)
            )
            if response.status_code in [200, 201]:
                print(f"[HTTP] POST exitoso a {url}")
                return True
            else:
                print(f"[HTTP] Error {response.status_code}: {response.text}")
                return False
        except Exception as e:
            print(f"[HTTP] Excepción: {str(e)}")
            return False
