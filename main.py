import json
import os
from http.client import HTTPException

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Small Business Loan API")

# File where data will be stored
DATA_FILE = "applications.json"


class LoanRequest(BaseModel):
    business_name: str
    annual_income: float
    credit_score: int
    requested_amount: float


@app.get("/")
def read_root():
    return {"status": "Active", "version": "1.1"}


@app.post("/apply")
def apply_for_loan(request: LoanRequest):
    # 1. Determine decision logic
    is_approved = request.credit_score > 650 and request.annual_income > (request.requested_amount * 0.2)
    risk_score = 0.15 if is_approved else 0.85

    # 2. Create the result dictionary
    result = {
        "business_name": request.business_name,
        "annual_income": request.annual_income,
        "credit_score": request.credit_score,
        "requested_amount": request.requested_amount,
        "decision": "Approved" if is_approved else "Rejected",
        "risk_score": risk_score
    }

    # 3. Save to JSON file
    save_to_json(result)

    return {
        "business_name": result["business_name"],
        "annual_income": result["annual_income"],
        "credit_score": result["credit_score"],
        "requested_amount": result["requested_amount"],
        "decision": result["decision"],
        "risk_score": result["risk_score"],
        "message": "Application processed and saved successfully"
    }

@app.get("/applications")
def get_all_applications():
    if not os.path.exists(DATA_FILE):
        return {"applications": []}
    with open(DATA_FILE, "r") as file:
        try:
            data = json.load(file)
            return {"total_count":len(data), "applications": data}
        except json.JSONDecodeError:
            return {"applications: ":[]}

@app.get("/applications/{name}")
def get_applicaton_by_name(name: str):
    if not os.path.exists(DATA_FILE):
        raise HTTPException(status_code=404, detail="Application not found")
    with open(DATA_FILE, "r") as file:
        data=json.load(file)

    match=next((item for item in data if item["business_name"].lower()==name.lower()), None)  #This pulls the first result found.

    if match:
        return match
    raise HTTPException(status_code=404, detail="Business application not found")


@app.delete("/applications/{name}")
def delete_application(name: str):
    if not os.path.exists(DATA_FILE):
        raise HTTPException(status_code=404, detail="No data file found")

    with open(DATA_FILE, "r") as file:
        data = json.load(file)

    # Filter out the one we want to delete
    original_count = len(data)
    updated_data = [item for item in data if item["business_name"].lower() != name.lower()]

    if len(updated_data) == original_count:
        raise HTTPException(status_code=404, detail="Business not found to delete")

    with open(DATA_FILE, "w") as file:
        json.dump(updated_data, file, indent=4)

    return {"message": f"Successfully deleted application for {name}"}



def save_to_json(new_data):
    # Check if file exists; if not, start with an empty list
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as file:
            try:
                data_list = json.load(file)
            except json.JSONDecodeError:
                data_list = []
    else:
        data_list = []

    # Append the new application
    data_list.append(new_data)

    # Write back to the file
    with open(DATA_FILE, "w") as file:
        json.dump(data_list, file, indent=4)
print("Hello")