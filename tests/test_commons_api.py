
import requests
import json

API_URL = "https://commons.wikimedia.org/w/api.php"

params = {
    "action": "query",
    "format": "json",
    "formatversion": 2,
    "generator": "search",
    "gsrsearch": "humanoid robot",
    "gsrnamespace": 6,
    "gsrlimit": 10,
    "prop": "imageinfo",
    "iiprop": "url|extmetadata",
    "iiurlwidth": 1920,
}

headers = {
    "User-Agent": "AINewsBot/1.0 (AI news video project)"
}

try:
    response = requests.get(
        API_URL,
        params=params,
        headers=headers,
        timeout=30,
    )

    print("HTTP STATUS:", response.status_code)
    response.raise_for_status()

    data = response.json()

    if "errors" in data:
        print("API ERRORS:")
        print(json.dumps(data["errors"], indent=2))

    pages = data.get("query", {}).get("pages", [])

    print("RESULT COUNT:", len(pages))

    for page in pages:
        info = page.get("imageinfo", [{}])[0]
        metadata = info.get("extmetadata", {})

        print("\nTITLE:", page.get("title"))
        print("IMAGE URL:", info.get("thumburl") or info.get("url"))
        print(
            "LICENSE:",
            metadata.get("LicenseShortName", {}).get("value")
        )
        print("PAGE:", page.get("fullurl"))

    if not pages:
        print("\nRAW RESPONSE:")
        print(json.dumps(data, indent=2)[:5000])

except requests.RequestException as error:
    print("REQUEST ERROR:", error)
except ValueError as error:
    print("JSON ERROR:", error)
