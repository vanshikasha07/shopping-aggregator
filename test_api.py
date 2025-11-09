import requests

print("Testing DummyJSON API...")

try:
    r = requests.get("https://dummyjson.com/products", timeout=5, verify=False)
    print("Status:", r.status_code)
    print("Success!")
except Exception as e:
    print("ERROR:", e)
