import os
import time
import requests

API_URL = os.getenv("API_URL", "http://api:8000")

ADS = [
    {
        "title": "iPhone 12 128GB",
        "description": "Состояние отличное, есть коробка и зарядка",
        "category": "electronics",
        "price": 35000,
    },
    {
        "title": "MacBook Air M1 2020",
        "description": "8GB RAM, 256GB SSD, аккумулятор 87%, без царапин",
        "category": "electronics",
        "price": 68000,
    },
    {
        "title": "Игровая консоль Xbox Series S",
        "description": "2 контроллера, Game Pass на 3 месяца, тихая работа",
        "category": "electronics",
        "price": 25000,
    },
    {
        "title": "Коляска прогулочная",
        "description": "Лёгкая, складывается одной рукой, дождевик в комплекте",
        "category": "kids",
        "price": 9000,
    },
    {
        "title": "Диван раскладной серый",
        "description": "Спальное место 200x140, ниша для белья, без пятен",
        "category": "furniture",
        "price": 22000,
    },
    {
        "title": "Горный велосипед Trek",
        "description": "Алюминиевая рама, дисковые тормоза, 27 скоростей",
        "category": "sport",
        "price": 28000,
    },
    {
        "title": "Фотоаппарат Canon EOS 80D",
        "description": "Пробег 25k, кит 18-55, ремень, батарея, зарядка",
        "category": "photo",
        "price": 42000,
    },
    {
        "title": "Робот-пылесос Xiaomi",
        "description": "Lidar, уборка 120 м², контейнер 450 мл, HEPA фильтр",
        "category": "home",
        "price": 15000,
    },
    {
        "title": "Стиральная машина Bosch 7 кг",
        "description": "1200 об/мин, эко-режим, тихая, без накипи",
        "category": "appliances",
        "price": 27000,
    },
    {
        "title": "Кроссовки Nike Air Zoom",
        "description": "Беговые, размер 42, новые, оригинал",
        "category": "fashion",
        "price": 7000,
    },
]


def main() -> None:
    print(f"API_URL={API_URL}")
    for idx, ad in enumerate(ADS, start=1):
        try:
            resp = requests.post(f"{API_URL}/index", json=ad, timeout=30)
            resp.raise_for_status()
            print(f"[{idx}/{len(ADS)}] queued: {ad['title']}")
        except Exception as exc:  # pylint: disable=broad-except
            print(f"[{idx}/{len(ADS)}] failed: {ad['title']} -> {exc}")
        time.sleep(0.2)

    print("Готово. Дайте воркеру ~15 секунд на первую индексацию (загрузка модели).")


if __name__ == "__main__":
    main()

