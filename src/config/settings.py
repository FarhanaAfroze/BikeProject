#this file handles your snowflake credentials
import os #in python import os imports the os module. it allows pythong to interact
#with your computer os system such as working with files and folders, getting env variables, checks file paths
from dotenv import load_dotenv

load_dotenv()

snowflake_config = {
    "user": os.getenv("snowflake_user"),
    "password": os.getenv("snowflake_password"),
    "account": os.getenv("snowflake_account"),
    "warehouse": os.getenv("snowflake_warehouse"),
    "database": "citibike_db",
    "schema": "RAW"
}