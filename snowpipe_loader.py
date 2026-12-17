import os
from pathlib import Path

import snowflake.connector
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Connect to Snowflake
conn = snowflake.connector.connect(
    account=os.getenv("SNOWFLAKE_ACCOUNT"),
    user=os.getenv("SNOWFLAKE_USER"),
    password=os.getenv("SNOWFLAKE_PASSWORD"),
    warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
    database=os.getenv("SNOWFLAKE_DATABASE"),
    schema=os.getenv("SNOWFLAKE_SCHEMA"),
    role=os.getenv("SNOWFLAKE_ROLE")
)

cursor = conn.cursor()

try:
    # Local CSV file
    file_path = [
     Path("data/raw/2013/09/201309-citibike-tripdata_1.csv").resolve(),
     Path("data/raw/2013/10/201310-citibike-tripdata_1.csv").resolve(),
    ]

    # Upload CSV to Snowflake internal stage
    for file_paths in file_path:
        put_sql = f"""
            PUT file://{file_paths.as_posix()}
            @CITIBIKE_DB.RAW.csv_citibike_stage
            AUTO_COMPRESS=TRUE
            OVERWRITE=TRUE
        """

        cursor.execute(put_sql)

        print("File uploaded to Snowflake stage!")

    # Verify uploaded file
    cursor.execute("""
        LIST @CITIBIKE_DB.RAW.csv_citibike_stage
    """)

    for row in cursor.fetchall():
        print(row)

finally:
    cursor.close()
    conn.close()