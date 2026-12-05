from __future__ import annotations
import asyncio, json, requests
from apify import Actor
from bs4 import BeautifulSoup

async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}
        urls = inp.get("storeUrls") or ["https://www.allbirds.com"]
        headers = {"User-Agent": "SmartCalcEcomSpy/1.0"}
        for u in urls:
            base = (u["url"] if isinstance(u, dict) else str(u)).rstrip("/")
            try:
                r = requests.get(f"{base}/products.json?limit=25", headers=headers, timeout=15)
                if r.status_code == 200 and "products" in r.text:
                    for p in r.json().get("products", [])[:25]:
                        v = (p.get("variants") or [{}])[0]
                        await Actor.push_data({
                            "store": base,
                            "title": p.get("title", ""),
                            "vendor": p.get("vendor", ""),
                            "price": v.get("price", ""),
                            "compare_at_price": v.get("compare_at_price", ""),
                            "available": v.get("available", True),
                            "product_url": f"{base}/products/{p.get('handle', '')}",
                        })
                else:
                    hr = requests.get(base, headers=headers, timeout=15)
                    soup = BeautifulSoup(hr.text, "html.parser")
                    await Actor.push_data({"store": base, "page_title": soup.title.string.strip() if soup.title else "", "http_status": hr.status_code})
            except Exception as exc:
                await Actor.push_data({"store": base, "error": str(exc)})

if __name__ == "__main__":
    asyncio.run(main())
