import asyncio
import aiohttp
import base64
import os

SUBS_FILE = "subs.txt"

async def fetch_and_count(session, url):
    try:
        # تنظیم هدر مرورگر برای جلوگیری از مسدود شدن توسط سرورها
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        async with session.get(url, headers=headers, timeout=20) as response:
            if response.status == 200:
                text = await response.text()
                
                # تلاش برای دیکود کردن بیس۶۴
                try:
                    decoded_data = base64.b64decode(text.strip()).decode('utf-8')
                except Exception:
                    decoded_data = text
                
                # شمارش خطوط پر (کانفیگ‌ها)
                configs = [line for line in decoded_data.split('\n') if line.strip()]
                return len(configs)
            else:
                print(f"❌ Error {response.status} for: {url}")
                return 0
    except Exception as e:
        print(f"⚠️ Failed to fetch {url} -> {e}")
        return 0

async def main():
    if not os.path.exists(SUBS_FILE):
        print(f"Error: {SUBS_FILE} not found!")
        return

    with open(SUBS_FILE, "r", encoding="utf-8") as f:
        links = [line.strip() for line in f if line.strip() and not line.startswith("#")]

    print(f"Loaded {len(links)} links. Starting check...\n")

    # محدود کردن کانکشن همزمان به ۳۰ تا برای پایداری بیشتر
    connector = aiohttp.TCPConnector(limit=30)
    async with aiohttp.ClientSession(connector=connector) as session:
        tasks = [fetch_and_count(session, url) for url in links]
        results = await asyncio.gather(*tasks)
        
        total_configs = sum(results)
        print(f"\n====================================")
        print(f"🎉 Total Configs Found: {total_configs:,}")
        print(f"====================================")

if __name__ == "__main__":
    asyncio.run(main())
