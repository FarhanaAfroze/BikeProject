#this file responsible only for extracting data
import requests
from datetime import datetime, timezone

def extract_stations(url):
    #url = "https://gbfs.citibikenyc.com/gbfs/en/station_information.json"
    response = requests.get(url, timeout=30)
    response.raise_for_status() # this checks if the requests succeeds(status code 200)
    # this line converts json response into python dictionary 
    data = response.json()
    #extract the stations
    stations= data["data"]["stations"]
    api_last_updated = data["last_updated"]

    extracted_at = datetime.now(timezone.utc).isoformat()
    print("stations extracted:", len(stations))

    return stations, api_last_updated, extracted_at