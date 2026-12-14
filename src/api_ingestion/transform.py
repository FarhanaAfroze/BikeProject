#this file converts the extracted json records directly into parquet using pyarrow

import pyarrow as pa
import pyarrow.parquet as pq 

def transform_to_parquet(stations, api_last_updated, extracted_at):

    records = [
        {
            **station,
            "api_last_updated": api_last_updated,
            "extracted_at": extracted_at
        }
        for station in stations
    ]

    #convert python dictionary into pyarrow table
    table = pa.Table.from_pylist(records)

    #write parquet file
    output_file = "data/raw/processed/citibike_stations.parquet"

    pq.write_table(table, output_file, compression="snappy")

    print("parquet file created:", output_file)

    return output_file