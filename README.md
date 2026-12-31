# India Air Quality Monitor

Fetches air quality for 34 Indian state and UT capitals using asyncio,
limits concurrent requests, handles failures and saves history to CSV.

## Run
pip install httpx pandas
python main.py

Data: Open-Meteo Air Quality API (model estimates, not sensor readings).