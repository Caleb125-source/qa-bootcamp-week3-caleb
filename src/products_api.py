import requests

BASE_URL = "https://api.practicesoftwaretesting.com"
PRODUCTS_URL = f"{BASE_URL}/products"

# Ask the API for JSON. Without this header, validation errors come back as a
# 404 "Resource not found" instead of a 422 with a useful message.
HEADERS = {"Accept": "application/json"}


def get_products() -> requests.Response:
    # timeout=10: if the server takes longer than 10 seconds, requests raises
    # requests.exceptions.Timeout instead of waiting forever.
    return requests.get(PRODUCTS_URL, timeout=10)


if __name__ == "__main__":
    response = get_products()
    print(f"Status code: {response.status_code}")
    # The body is JSON; "total" is the number of products across all pages.
    print(f"Total: {response.json()['total']}")
