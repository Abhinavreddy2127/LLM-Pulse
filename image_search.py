
import requests


def search_images(query, limit=3):

    url = "https://en.wikipedia.org/w/api.php"

    params = {
        "action": "query",
        "generator": "search",
        "gsrsearch": query,
        "gsrlimit": limit,
        "prop": "pageimages|info",
        "pithumbsize": 600,
        "inprop": "url",
        "format": "json"
    }

    headers = {
        "User-Agent": "LLMPulse/1.0 (Educational project)"
    }

    try:

        response = requests.get(
            url,
            params=params,
            headers=headers,
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

        pages = data.get(
            "query", {}
        ).get("pages", {})

        images = []

        for page in pages.values():

            thumbnail = page.get("thumbnail", {})

            if thumbnail.get("source"):

                images.append({
                    "title": page.get("title"),
                    "image_url": thumbnail["source"],
                    "source": page.get("fullurl", "")
                })

        return images

    except requests.RequestException:

        return []
