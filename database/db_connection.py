import mysql.connector
def get_connection():
    connection=mysql.connector.connect(host="localhost",user="root",password="NewPassword@123",database="job_market_db")
    return connection
