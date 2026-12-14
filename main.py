from src.api_ingestion.extract import extract_stations
from src.api_ingestion.transform import transform_to_parquet
from src.api_ingestion.snowflake_load import load_to_snowflake
from pathlib import Path

# API configuration
API_URL = "https://gbfs.citibikenyc.com/gbfs/en/station_information.json"

def main():
    # Project directory
    #project_folder = Path(__file__).parent #It identifies your project root directory.
    project_folder = Path.cwd()
    # Step 1: Extract
    stations, api_last_updated, extracted_at = extract_stations(API_URL)

    # Step 2: Transform JSON into Parquet
    parquet_file = transform_to_parquet(
        stations,
        api_last_updated,
        extracted_at
    )

    # Step 3: Load Parquet into Snowflake
    csv_files = list(project_folder.rglob("*.csv")) #Finds all CSV files in your project, including files inside subfolders.
    load_to_snowflake(parquet_file, csv_files)

    print("Citi Bike ETL pipeline completed!")


if __name__ == "__main__":
    main()