from pymongo import MongoClient

MONGO_URI = "mongodb://localhost:27017"
client = MongoClient(MONGO_URI)

db = client['insurance_mongo']

# колекції
clients_collection = db['clients']
policies_collection = db['policies']
risks_collection = db['risks']