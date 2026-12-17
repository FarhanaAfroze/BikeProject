This project handles data ingestion into Snowflake. It ingests data through APIs, converts JSON files into Parquet format, and loads them into a Snowflake stage. It then creates tables and loads the Parquet data into those tables. Additionally, it supports loading CSV files directly into Snowflake tables.


It also handled data ingestion using Snowpipe, where the application instructed Snowpipe on which staged files to load into Snowflake. The ingestion process was automated using the Snowflake Ingest Python SDK
