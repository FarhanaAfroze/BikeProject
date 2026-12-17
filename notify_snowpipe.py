import os
import time
from pathlib import Path

import snowflake.connector
from dotenv import load_dotenv

from snowflake.ingest import SimpleIngestManager, StagedFile

from cryptography.hazmat.primitives.serialization import (
    load_pem_private_key,
    Encoding,
    PrivateFormat,
    NoEncryption
)

load_dotenv()

account = os.getenv("SNOWFLAKE_ACCOUNT")
user = os.getenv("SNOWFLAKE_USER")
pipe = "CITIBIKE_DB.RAW.BIKE_PIPE"

# Load private key
key_path = Path(os.getenv("SNOWFLAKE_PRIVATE_KEY_PATH"))

with open(key_path, "rb") as key_file:
    private_key = load_pem_private_key(
        key_file.read(),
        password=None
    )

private_key_text = private_key.private_bytes(
    Encoding.PEM,
    PrivateFormat.PKCS8,
    NoEncryption()
).decode("utf-8")

# Connect to Snowflake
conn = snowflake.connector.connect(
    account=account,
    user=user,
    private_key=private_key.private_bytes(
        Encoding.DER,
        PrivateFormat.PKCS8,
        NoEncryption()
    ),
    database=os.getenv("SNOWFLAKE_DATABASE"),
    schema=os.getenv("SNOWFLAKE_SCHEMA")
)

cursor = conn.cursor()

try:
    # Retrieve staged files and sizes
    cursor.execute("""
        LIST @CITIBIKE_DB.RAW.csv_citibike_stage
    """)

    staged_files = []

    for row in cursor.fetchall():

        file_name = row[0].split("/")[-1]
        file_size = row[1]

        staged_files.append(
            StagedFile(file_name, file_size)
        )

    print("Files found in stage:", staged_files)

finally:
    cursor.close()
    conn.close()

# Initialize Snowpipe manager
manager = SimpleIngestManager(
    account=account,
    host=f"{account}.snowflakecomputing.com",
    user=user,
    pipe=pipe,
    private_key=private_key_text
)

# Notify Snowpipe
if staged_files:

    response = manager.ingest_files(staged_files)

    print("Snowpipe response:", response)

    if response["responseCode"] == "SUCCESS":
        print("Files submitted successfully!")

        for attempt in range(12):
            time.sleep(10)

            history = manager.get_history()

            if history and history.get("files"):
                print("Snowpipe load history:")
                print(history)
                break
        else:
            print("Files submitted; load not yet visible in report.")

    else:
        print("Snowpipe submission failed:", response)

else:
    print("No staged files found.")
