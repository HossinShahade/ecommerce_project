import threading
import requests

# First create a product with stock=1 via admin panel, get its ID
PRODUCT_ID = 1
ORDER_URL = 'http://localhost:8000/api/order/'

# You'll need a valid session token — get it from logging in via admin
HEADERS = {'Authorization': 'Token your_token_here', 'Content-Type': 'application/json'}

def try_order():
    response = requests.post(ORDER_URL, json={'product_id': PRODUCT_ID, 'quantity': 1}, auth=('grizz', '1234'), headers=HEADERS)
    print(response.json())

threads = [threading.Thread(target=try_order) for _ in range(20)]
for t in threads:
    t.start()
for t in threads:
    t.join()