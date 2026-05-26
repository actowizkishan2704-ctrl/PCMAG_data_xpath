from lxml import html
from rich import print
from urllib.parse import urljoin
from curl_cffi import requests
import json
import time

headers = {
    'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
    'accept-language': 'en-US,en;q=0.9',
    'cache-control': 'no-cache',
    'pragma': 'no-cache',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36',
}

base_url = "https://www.pcmag.com"

response = requests.get("https://www.pcmag.com/picks",impersonate="chrome120",headers=headers)
print("MAIN STATUS:", response.status_code)
html_content = html.fromstring(response.text)
category_links = html_content.xpath('//a[contains(@href,"/picks/")]/@href')
unique_links = []

for link in category_links:
    full_link = urljoin(base_url, link)
    if full_link not in unique_links:
        unique_links.append(full_link)

print(f"\nTOTAL CATEGORIES: {len(unique_links)}")

all_products = []

for category_url in unique_links:
    print(f"\nSCRAPING: {category_url}")
    try:

        category_response = requests.get(category_url,impersonate="chrome120",headers=headers)
        print("STATUS:", category_response.status_code)

        if category_response.status_code != 200:
            continue
        category_html = html.fromstring(category_response.text)

        products = category_html.xpath("//div[contains(@class, 'flex flex-col gap-6')]//div[contains(@class, 'flex flex-col gap-y-6')]")

        print("PRODUCTS FOUND:", len(products))

        for product in products:
            try:

                product_name = product.xpath(".//h3/a/text()")
                product_name = (product_name[0].strip() if product_name else None)
                product_url = product.xpath(".//h3/a/@href")
                product_url = (urljoin(base_url, product_url[0])if product_url else None)
                price = product.xpath(".//span[contains(@class,'inline-block')]/text()")
                product_price = (price[0].strip() if price else None)
                pros = product.xpath(".//ul[contains(@class,'text-sm')]//li//text()")
                pros = [val.strip() for val in pros if val.strip()]
                cons = product.xpath(".//div[contains(@class,'bg-red')]//li//span/text()")
                cons = [val.strip() for val in cons if val.strip()]

                all_products.append({
                    "product_name": product_name,
                    "product_url": product_url,
                    "product_price": product_price,
                    "pros": pros,
                    "cons": cons
                })

            except Exception as e:
                print("PRODUCT ERROR:", e)
        time.sleep(1)
    except Exception as e:
        print("CATEGORY ERROR:", e)

with open("pcmag_products.json","w",encoding="utf-8") as f:
    json.dump(all_products,f,indent=4,ensure_ascii=False)

print(f"\nTOTAL PRODUCTS: {len(all_products)}")
