import requests

BASE_URL = "http://localhost:8080/ads"

# 1. Создание объявления
ad = {"title": "Продам велосипед", "description": "Красный велосипед", "owner": "Denis"}
resp = requests.post(BASE_URL, json=ad)
print("POST:", resp.json())

# 2. Получение всех объявлений
resp = requests.get(BASE_URL)
ads = resp.json()
print("GET all:", ads)

# 3. Получение объявления по ID
ad_id = ads[0]["id"]
resp = requests.get(f"{BASE_URL}/{ad_id}")
print("GET one:", resp.json())

# 4. Обновление объявления
update = {"title": "Продам горный велосипед"}
resp = requests.put(f"{BASE_URL}/{ad_id}", json=update)
print("PUT:", resp.json())

# 5. Удаление объявления
resp = requests.delete(f"{BASE_URL}/{ad_id}")
print("DELETE:", resp.json())
