"""Simple test server for demonstrating the fuzzer."""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import uvicorn

app = FastAPI()


class User(BaseModel):
    username: str
    email: str
    age: Optional[int] = None


class OrderItem(BaseModel):
    product_id: int
    quantity: int


class Order(BaseModel):
    user_id: int
    items: List[OrderItem]
    total: Optional[float] = None


@app.post("/users")
async def create_user(user: User):
    """Create user endpoint with intentional bugs."""
    
    # Bug 1: Stack trace on very long username
    if len(user.username) > 1000:
        raise Exception(f"Username too long: {len(user.username)}")
    
    # Bug 2: Error on negative age
    if user.age and user.age < 0:
        raise HTTPException(status_code=500, detail=f"Invalid age: {user.age}")
    
    # Bug 3: Injection vulnerability (just for demo)
    if "'" in user.username or "<script>" in user.username:
        return {"error": f"SQL injection detected: {user.username}", "traceback": "at line 42"}
    
    return {"id": 1, "username": user.username, "email": user.email}


@app.post("/orders")
async def create_order(order: Order):
    """Create order endpoint with intentional bugs."""
    
    # Bug 1: Division by zero
    if order.user_id == 0:
        total = 100 / order.user_id  # This will crash
    
    # Bug 2: Null pointer on empty items
    if not order.items:
        item = order.items[0]  # This will crash
    
    # Bug 3: Stack overflow on too many items
    if len(order.items) > 100:
        raise Exception(f"Too many items: {len(order.items)}")
    
    return {"id": 1, "status": "created"}


if __name__ == "__main__":
    print("Starting test server on http://localhost:8000")
    print("This server has intentional bugs for fuzzing demonstration")
    uvicorn.run(app, host="0.0.0.0", port=8000)

