from pymongo import MongoClient
client = MongoClient("mongodb://localhost:27017/")
db = client['loan_app']
applications = db['applications']

def save_application(data):
    applications.insert_one(data)
