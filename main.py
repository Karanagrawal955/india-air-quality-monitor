import os
import asyncio
import httpx
import pandas as pd
from pathlib import Path

URL = "https://air-quality-api.open-meteo.com/v1/air-quality"

async def fetch_city(client, name, lat, lon):
    params = {"latitude": lat, "longitude": lon, "current": "pm2_5,us_aqi"}
    r = await client.get(URL, params=params)
    r.raise_for_status()
    return name, r.json()["current"]

async def safe_fetch(client, limit, name, lat, lon):
    async with limit:
        try:
            return await fetch_city(client, name, lat, lon)
        except httpx.HTTPError as e:
            print("Failed:", name, type(e).__name__)
            return None

CITIES = [
    ("Amaravati", 16.51, 80.52), ("Itanagar", 27.08, 93.61),
    ("Dispur", 26.14, 91.79), ("Patna", 25.59, 85.14),
    ("Raipur", 21.25, 81.63), ("Panaji", 15.49, 73.83),
    ("Gandhinagar", 23.22, 72.65), ("Chandigarh", 30.73, 76.78),
    ("Shimla", 31.10, 77.17), ("Ranchi", 23.34, 85.31),
    ("Bengaluru", 12.97, 77.59), ("Thiruvananthapuram", 8.52, 76.94),
    ("Bhopal", 23.26, 77.41), ("Mumbai", 19.08, 72.88),
    ("Imphal", 24.82, 93.94), ("Shillong", 25.58, 91.89),
    ("Aizawl", 23.73, 92.72), ("Kohima", 25.67, 94.11),
    ("Bhubaneswar", 20.30, 85.82), ("Jaipur", 26.91, 75.79),
    ("Gangtok", 27.33, 88.61), ("Chennai", 13.08, 80.27),
    ("Hyderabad", 17.39, 78.49), ("Agartala", 23.83, 91.29),
    ("Lucknow", 26.85, 80.95), ("Dehradun", 30.32, 78.03),
    ("Kolkata", 22.57, 88.36), ("Delhi", 28.61, 77.21),
    ("Port Blair", 11.62, 92.73), ("Daman", 20.40, 72.83),
    ("Srinagar", 34.08, 74.80), ("Leh", 34.15, 77.58),
    ("Kavaratti", 10.57, 72.64), ("Puducherry", 11.94, 79.81),
]

async def send_alert(results):
    bad = [f"{name}: {d['us_aqi']}" for name, d in results if d["us_aqi"] > 150]
    if not bad:
        print("No city above 150")
        return
    async with httpx.AsyncClient() as client:
        r = await client.post(
            os.environ["https://discord.com/api/webhooks/1588112591337689090/bukYncBRUkAMi04KBCIlpFZ4maCiWdRQNe3AUSY8sAWAoUgxwUly4VhlBifsN6FqYwY_"],
            json={"content": "Unhealthy air:\n" + "\n".join(bad)},
        )
        r.raise_for_status()
    print("Alert sent")

async def main():
    limit = asyncio.Semaphore(5)
    async with httpx.AsyncClient() as client:
        results = await asyncio.gather(
            *[safe_fetch(client, limit, name, lat, lon) for name, lat, lon in CITIES]
        )

    results = [r for r in results if r is not None]
    results.sort(key=lambda item: item[1]["us_aqi"], reverse=True)

    for name, data in results:
        print(name, data["pm2_5"], data["us_aqi"])

    rows = [{"city": name, **data} for name, data in results]
    df = pd.DataFrame(rows)
    file = Path("history.csv")
    df.to_csv(file, mode="a", header=not file.exists(), index=False)
    print("Saved", len(df), "rows")

    await send_alert(results)

asyncio.run(main())