from pymongo import MongoClient

client = MongoClient('localhost', 27017)

#переходимо до бази даних insurance_mongo
db = client['insurance_mongo']

#колекції
clients_collection = db['clients']
policies_collection = db['policies']
risks_collection = db['risks']

print("✅ Підключення до MongoDB успішне!")
print(f"📁 База даних: {db.name}")
print(f"📂 Колекції: {db.list_collection_names()}")

#тестовий документ
test_client = {
    "name": "Тестовий Клієнт",
    "email": "test@mongodb.com",
    "age": 25,
    "role": "user"
}

result = clients_collection.insert_one(test_client)
print(f"✅ Додано тестового клієнта з ID: {result.inserted_id}")

client.close()