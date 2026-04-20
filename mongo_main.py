from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from typing import List
from bson import ObjectId

from mongo_config import clients_collection, policies_collection, risks_collection, db
from mongo_schemas import ClientCreate, ClientOut, PolicyCreate, PolicyOut, RiskCreate, RiskOut
from mongo_auth import get_current_user_role, require_admin

# кастомізація OpenAPI
app = FastAPI(
    title="Страхування життя та здоров'я API (MongoDB)",
    description="Система управління страховими полісами з ролями - версія на MongoDB",
    version="2.0.0",
    contact={
        "name": "Бойчук Ірина",
        "email": "boichuk.iryna@email.com",
    },
)

# монтуємо статичні файли (HTML)
app.mount("/static", StaticFiles(directory="public", html=True), name="static")


#  HTML сторінка
@app.get("/", response_class=FileResponse)
def get_index():
    return FileResponse("public/index.html")


#  CRUD для клієнтів

@app.get("/api/clients", response_model=List[ClientOut])
def get_clients(role: str = Depends(get_current_user_role)):
    clients = list(clients_collection.find())
    for c in clients:
        c["id"] = str(c["_id"])
    return clients


@app.get("/api/clients/{client_id}", response_model=ClientOut)
def get_client(client_id: str, role: str = Depends(get_current_user_role)):
    if not ObjectId.is_valid(client_id):
        raise HTTPException(status_code=400, detail="Невірний ID")
    client = clients_collection.find_one({"_id": ObjectId(client_id)})
    if not client:
        raise HTTPException(status_code=404, detail="Клієнта не знайдено")
    client["id"] = str(client["_id"])
    return client


@app.post("/api/clients", response_model=ClientOut, status_code=status.HTTP_201_CREATED)
def create_client(client: ClientCreate, role: str = Depends(require_admin)):
    client_dict = client.dict()
    result = clients_collection.insert_one(client_dict)
    client_dict["id"] = str(result.inserted_id)
    client_dict["role"] = "user"
    return client_dict


@app.put("/api/clients/{client_id}", response_model=ClientOut)
def update_client(client_id: str, client: ClientCreate, role: str = Depends(require_admin)):
    if not ObjectId.is_valid(client_id):
        raise HTTPException(status_code=400, detail="Невірний ID")
    result = clients_collection.update_one(
        {"_id": ObjectId(client_id)},
        {"$set": client.dict()}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Клієнта не знайдено")
    updated = clients_collection.find_one({"_id": ObjectId(client_id)})
    updated["id"] = str(updated["_id"])
    return updated


@app.delete("/api/clients/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_client(client_id: str, role: str = Depends(require_admin)):
    if not ObjectId.is_valid(client_id):
        raise HTTPException(status_code=400, detail="Невірний ID")
    result = clients_collection.delete_one({"_id": ObjectId(client_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Клієнта не знайдено")
    return


#  CRUD для полісів

@app.get("/api/policies", response_model=List[PolicyOut])
def get_policies(role: str = Depends(get_current_user_role)):
    policies = list(policies_collection.find())
    for p in policies:
        p["id"] = str(p["_id"])
    return policies


@app.get("/api/policies/{policy_id}", response_model=PolicyOut)
def get_policy(policy_id: str, role: str = Depends(get_current_user_role)):
    if not ObjectId.is_valid(policy_id):
        raise HTTPException(status_code=400, detail="Невірний ID")
    policy = policies_collection.find_one({"_id": ObjectId(policy_id)})
    if not policy:
        raise HTTPException(status_code=404, detail="Поліс не знайдено")
    policy["id"] = str(policy["_id"])
    return policy


@app.post("/api/policies", response_model=PolicyOut, status_code=status.HTTP_201_CREATED)
def create_policy(policy: PolicyCreate, role: str = Depends(require_admin)):
    # Перевіряємо, чи існує клієнт
    if not ObjectId.is_valid(policy.client_id):
        raise HTTPException(status_code=400, detail="Невірний ID клієнта")
    client = clients_collection.find_one({"_id": ObjectId(policy.client_id)})
    if not client:
        raise HTTPException(status_code=404, detail="Клієнта не знайдено")

    policy_dict = policy.dict()
    policy_dict["status"] = "active"
    result = policies_collection.insert_one(policy_dict)
    policy_dict["id"] = str(result.inserted_id)
    return policy_dict


@app.put("/api/policies/{policy_id}", response_model=PolicyOut)
def update_policy(policy_id: str, policy: PolicyCreate, role: str = Depends(require_admin)):
    if not ObjectId.is_valid(policy_id):
        raise HTTPException(status_code=400, detail="Невірний ID")
    result = policies_collection.update_one(
        {"_id": ObjectId(policy_id)},
        {"$set": policy.dict()}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Поліс не знайдено")
    updated = policies_collection.find_one({"_id": ObjectId(policy_id)})
    updated["id"] = str(updated["_id"])
    return updated


@app.delete("/api/policies/{policy_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_policy(policy_id: str, role: str = Depends(require_admin)):
    if not ObjectId.is_valid(policy_id):
        raise HTTPException(status_code=400, detail="Невірний ID")
    result = policies_collection.delete_one({"_id": ObjectId(policy_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Поліс не знайдено")
    return


#  CRUD для ризиків

@app.get("/api/risks", response_model=List[RiskOut])
def get_risks(role: str = Depends(get_current_user_role)):
    risks = list(risks_collection.find())
    for r in risks:
        r["id"] = str(r["_id"])
    return risks


@app.post("/api/risks", response_model=RiskOut, status_code=status.HTTP_201_CREATED)
def create_risk(risk: RiskCreate, role: str = Depends(require_admin)):
    risk_dict = risk.dict()
    result = risks_collection.insert_one(risk_dict)
    risk_dict["id"] = str(result.inserted_id)
    return risk_dict


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000, reload=True)