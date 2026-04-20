
def create_client_document(name, email, age, role="user"):
    """Створює документ клієнта"""
    return {
        "name": name,
        "email": email,
        "age": age,
        "role": role
    }

def create_policy_document(policy_number, sum_insured, client_id):
    """Створює документ поліса з посиланням на клієнта"""
    return {
        "policy_number": policy_number,
        "sum_insured": sum_insured,
        "client_id": client_id,
        "status": "active",
        "created_at": None
    }

def create_risk_document(name, severity):
    """Створює документ ризику"""
    return {
        "name": name,
        "severity": severity
    }