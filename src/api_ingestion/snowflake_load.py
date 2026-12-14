import snowflake.connector
from pathlib import Path

from src.config.settings import snowflake_config
#from src.file_type import read_file

#project_folder = Path.cwd()

def load_to_snowflake(parquet_file, csv_files):
    conn = snowflake.connector.connect(
        **snowflake_config
    )
    
    #csv_files = list(project_folder.rglob("*.csv"))

    cursor = conn.cursor()
    try:
        # step 1: upload parquet to snowflake stage
        file_path = Path(parquet_file).resolve().as_posix()
    
        put_sql = f"""
            PUT 'file://{file_path}'
            @CITIBIKE_STAGE
            AUTO_COMPRESS=FALSE
            OVERWRITE=TRUE
        """
        
        cursor.execute(put_sql)
        print("Parquet uploaded to Snowflake!")

        for csv_file in csv_files:
            csv_path = Path(csv_file).resolve().as_posix()

            cursor.execute(f"""
                PUT 'file://{csv_path}'
                @csv_citibike_stage
                AUTO_COMPRESS=FALSE
                OVERWRITE=TRUE
            """)
            print(f"CSV uploaded: {csv_file}")

        
        


         # Step 2: Create raw table if it doesn't exist
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS CITIBIKE_RAW (
                RECORD VARIANT
            )
        """)
        cursor.execute("""
            CREATE OR REPLACE TABLE BIKE_TRIPS (
                TRIPDURATION NUMBER,
                STARTTIME TIMESTAMP_NTZ,
                STOPTIME TIMESTAMP_NTZ,
                START_STATION_ID NUMBER,
                START_STATION_NAME VARCHAR(255),
                END_STATION_ID FLOAT,
                END_STATION_NAME VARCHAR(255),
                BIKEID NUMBER,
                USERTYPE VARCHAR(50),
                BIRTH_YEAR FLOAT,
                GENDER NUMBER
            )
        """)

        print("Raw table created or already exists!")

        # step 3: load parquet into snowflake
        cursor.execute("""
            COPY INTO CITIBIKE_RAW (RECORD)
            FROM (
                SELECT $1
                FROM @CITIBIKE_STAGE/citibike_stations.parquet
            )
            FILE_FORMAT = (TYPE = PARQUET)
        """)

        for csv_file in csv_files:
            file_name = Path(csv_file).name

            cursor.execute("""
                COPY INTO BIKE_TRIPS (
                    TRIPDURATION,
                    STARTTIME,
                    STOPTIME,
                    START_STATION_ID,
                    START_STATION_NAME,
                    END_STATION_ID,
                    END_STATION_NAME,
                    BIKEID,
                    USERTYPE,
                    BIRTH_YEAR,
                    GENDER
                )
                FROM @csv_citibike_stage
                Files = ('{file_name}')
                FILE_FORMAT = (FORMAT_NAME = CSV_FORMAT)
                ON_ERROR = 'CONTINUE';
            """)

        print("Data loaded into Snowflake!")

    finally:

        cursor.close()
        conn.close()