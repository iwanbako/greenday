import json
import urllib.request
import xml.etree.ElementTree as ET

# --- KONFIGURASI GREENFRESH.CO.ID ---
DOMAIN = "www.greenfresh.co.id"
INDEXNOW_KEY = "b20c41ca4a364c3080c08ae987cb0e9b"

SITEMAP_URL = f"https://{DOMAIN}/sitemap-0.xml"  # Sesuaikan jika path sitemap Astro Anda berbeda (misal: /sitemap.xml)
KEY_LOCATION = f"https://{DOMAIN}/{INDEXNOW_KEY}.txt"
INDEXNOW_ENDPOINT = "https://api.indexnow.org/indexnow"

# Batas maksimum URL per batch sesuai dokumentasi IndexNow (maksimal 10.000 per request)
BATCH_SIZE = 1000


def fetch_urls_from_sitemap(sitemap_url):
    print(f"Mengambil sitemap dari: {sitemap_url}")
    req = urllib.request.Request(
        sitemap_url, headers={"User-Agent": "IndexNow-Sitemap-Fetcher"}
    )
    try:
        with urllib.request.urlopen(req) as response:
            xml_content = response.read()
            root = ET.fromstring(xml_content)

            urls = []
            for elem in root.iter():
                # Menangani namespace XML sitemap standar (.xml)
                if elem.tag.endswith("loc"):
                    if elem.text:
                        urls.append(elem.text.strip())
            return urls
    except Exception as e:
        print(f"Gagal mengambil atau memparsing sitemap: {e}")
        return []


def submit_batch_to_indexnow(url_batch, batch_index, total_batches):
    payload = {
        "host": DOMAIN,
        "key": INDEXNOW_KEY,
        "keyLocation": KEY_LOCATION,
        "urlList": url_batch,
    }

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        INDEXNOW_ENDPOINT,
        data=data,
        headers={
            "Content-Type": "application/json; charset=utf-8",
            "User-Agent": "IndexNow-Python-Script",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req) as response:
            status_code = response.getcode()
            if status_code in [200, 202]:
                print(f"[Batch {batch_index}/{total_batches}] Sukses ({status_code}): Mengirim {len(url_batch)} URL.")
            else:
                print(f"[Batch {batch_index}/{total_batches}] Status ({status_code}): Gagal memproses batch.")

    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8", errors="ignore")
        status = e.code

        if status == 400:
            print(f"[Batch {batch_index}/{total_batches}] Error 400 (Bad Request) -> {error_body}")
        elif status == 403:
            print(f"[Batch {batch_index}/{total_batches}] Error 403 (Forbidden) -> {error_body}")
        elif status == 422:
            print(f"[Batch {batch_index}/{total_batches}] Error 422 (Unprocessable) -> {error_body}")
        elif status == 429:
            print(f"[Batch {batch_index}/{total_batches}] Error 429 (Too Many Requests) -> {error_body}")
        else:
            print(f"[Batch {batch_index}/{total_batches}] HTTP Error {status} -> {error_body}")

    except Exception as e:
        print(f"[Batch {batch_index}/{total_batches}] Error: {e}")


def submit_urls_in_batches(urls):
    if not urls:
        print("Tidak ada URL yang ditemukan untuk disubmit.")
        return

    total_urls = len(urls)
    batches = [urls[i:i + BATCH_SIZE] for i in range(0, total_urls, BATCH_SIZE)]
    total_batches = len(batches)

    print(f"\nDitemukan {total_urls} URL. Mulai mengirim dalam {total_batches} batch ke IndexNow...\n")

    for idx, batch in enumerate(batches, start=1):
        submit_batch_to_indexnow(batch, idx, total_batches)


if __name__ == "__main__":
    urls = fetch_urls_from_sitemap(SITEMAP_URL)
    if urls:
        submit_urls_in_batches(urls)