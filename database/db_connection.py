import os
from dotenv import load_dotenv
import mysql.connector

load_dotenv()

def get_connection():
    print("DB_HOST configured:",bool(os.getenv("DB_HOST")))
    print("DB_PORT configured:",bool(os.getenv("DB_PORT")))
    print("DB_USER configured:",bool(os.getenv("DB_USER")))
    print("DB_PASSWORD configured:",bool(os.getenv("DB_PASSWORD")))
    print("DB_NAME configured:",bool(os.getenv("DB_NAME")))
    return mysql.connector.connect(
        host=os.getenv("DB_HOST",),
        port=int(os.getenv("DB_PORT","3306")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )
