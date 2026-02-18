"""Universal test server that handles any OpenAPI spec with intentional bugs."""

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
import uvicorn
import json
import random

app = FastAPI(title="Universal Test API", version="1.0.0")

# Global storage for testing
users_db = []
orders_db = []
products_db = []
cart_db = []
addresses_db = []

class User(BaseModel):
    email: str
    password: str
    name: Optional[str] = None

class LoginRequest(BaseModel):
    email: str
    password: str

class Product(BaseModel):
    id: Optional[str] = None
    name: str
    price: float
    category: str
    stock: int = 0

class CartItem(BaseModel):
    product_id: str
    quantity: int

class Order(BaseModel):
    user_id: int
    items: List[CartItem]
    total: Optional[float] = None

class Address(BaseModel):
    line1: str
    city: str
    state: str
    postal_code: str
    country: str
    line2: Optional[str] = None

@app.post("/auth/register")
async def register(user: User):
    """Register endpoint with intentional bugs."""
    
    # Bug 1: Stack trace on very long email
    if len(user.email) > 1000:
        raise Exception(f"Email too long: {len(user.email)} characters")
    
    # Bug 2: Error on specific email patterns
    if "'" in user.email or "<script>" in user.email:
        return JSONResponse(
            status_code=500,
            content={"error": f"SQL injection detected: {user.email}", "traceback": "at line 42"}
        )
    
    # Bug 3: Division by zero on specific user_id
    if user.email == "admin@test.com":
        total = 100 / 0  # This will crash
    
    # Bug 4: Null pointer on empty password
    if not user.password:
        result = user.password[0]  # This will crash
    
    users_db.append(user.dict())
    return {"id": len(users_db), "email": user.email, "message": "User created"}

@app.post("/auth/login")
async def login(login_req: LoginRequest):
    """Login endpoint with intentional bugs."""
    
    # Bug 1: Stack overflow on too many login attempts
    if len(login_req.email) > 100:
        raise Exception(f"Too many characters: {len(login_req.email)}")
    
    # Bug 2: Error on specific patterns
    if "admin" in login_req.email.lower():
        return JSONResponse(
            status_code=500,
            content={"error": "Access denied", "traceback": "Security violation at line 15"}
        )
    
    # Bug 3: Memory error on large password
    if len(login_req.password) > 10000:
        raise MemoryError("Password too large")
    
    return {"token": "fake-jwt-token", "user_id": 1}

@app.get("/products")
async def get_products(
    category: Optional[str] = None,
    search: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None
):
    """Products endpoint with intentional bugs."""
    
    # Bug 1: Error on specific search terms
    if search and "drop" in search.lower():
        return JSONResponse(
            status_code=500,
            content={"error": "Database error", "traceback": "SQL injection attempt detected"}
        )
    
    # Bug 2: Division by zero on specific price range
    if min_price and max_price and min_price == 0:
        result = max_price / min_price  # This will crash
    
    # Bug 3: Stack trace on very long category
    if category and len(category) > 500:
        raise Exception(f"Category too long: {len(category)}")
    
    products = [
        {"id": "1", "name": "Test Product", "price": 10.0, "category": "test", "stock": 5},
        {"id": "2", "name": "Another Product", "price": 20.0, "category": "test", "stock": 3}
    ]
    
    return products

@app.get("/products/{product_id}")
async def get_product(product_id: str):
    """Get single product with intentional bugs."""
    
    # Bug 1: Error on specific product IDs
    if product_id == "0":
        return JSONResponse(
            status_code=500,
            content={"error": "Product not found", "traceback": "Null pointer at line 23"}
        )
    
    # Bug 2: Stack trace on very long ID
    if len(product_id) > 100:
        raise Exception(f"Product ID too long: {len(product_id)}")
    
    return {"id": product_id, "name": "Test Product", "price": 10.0}

@app.get("/cart")
async def get_cart():
    """Get cart with intentional bugs."""
    
    # Bug 1: Error when cart is empty
    if not cart_db:
        return JSONResponse(
            status_code=500,
            content={"error": "Cart is empty", "traceback": "Index out of bounds at line 8"}
        )
    
    return cart_db

@app.post("/cart/items")
async def add_to_cart(item: CartItem):
    """Add to cart with intentional bugs."""
    
    # Bug 1: Error on specific product IDs
    if item.product_id == "0":
        return JSONResponse(
            status_code=500,
            content={"error": "Invalid product", "traceback": "Division by zero at line 12"}
        )
    
    # Bug 2: Stack trace on very large quantity
    if item.quantity > 1000:
        raise Exception(f"Quantity too large: {item.quantity}")
    
    cart_db.append(item.dict())
    return {"message": "Item added to cart"}

@app.post("/checkout")
async def checkout(order: Order):
    """Checkout with intentional bugs."""
    
    # Bug 1: Error on specific user IDs
    if order.user_id == 0:
        total = 100 / order.user_id  # This will crash
    
    # Bug 2: Error on empty items
    if not order.items:
        item = order.items[0]  # This will crash
    
    # Bug 3: Stack overflow on too many items
    if len(order.items) > 100:
        raise Exception(f"Too many items: {len(order.items)}")
    
    orders_db.append(order.dict())
    return {"order_id": len(orders_db), "status": "confirmed"}

@app.get("/orders")
async def get_orders():
    """Get orders with intentional bugs."""
    
    # Bug 1: Error when no orders
    if not orders_db:
        return JSONResponse(
            status_code=500,
            content={"error": "No orders found", "traceback": "Empty list access at line 5"}
        )
    
    return orders_db

@app.get("/orders/{order_id}")
async def get_order(order_id: str):
    """Get single order with intentional bugs."""
    
    # Bug 1: Error on specific order IDs
    if order_id == "0":
        return JSONResponse(
            status_code=500,
            content={"error": "Order not found", "traceback": "Null pointer at line 18"}
        )
    
    return {"id": order_id, "status": "confirmed", "items": []}

@app.get("/addresses")
async def get_addresses():
    """Get addresses with intentional bugs."""
    
    # Bug 1: Error when no addresses
    if not addresses_db:
        return JSONResponse(
            status_code=500,
            content={"error": "No addresses found", "traceback": "Index out of bounds at line 3"}
        )
    
    return addresses_db

@app.post("/addresses")
async def add_address(address: Address):
    """Add address with intentional bugs."""
    
    # Bug 1: Error on specific patterns
    if "drop" in address.line1.lower():
        return JSONResponse(
            status_code=500,
            content={"error": "Invalid address", "traceback": "SQL injection detected at line 7"}
        )
    
    # Bug 2: Stack trace on very long address
    if len(address.line1) > 1000:
        raise Exception(f"Address too long: {len(address.line1)}")
    
    addresses_db.append(address.dict())
    return {"id": len(addresses_db), "message": "Address added"}

# Legacy endpoints for backward compatibility
@app.post("/users")
async def create_user(request: Request):
    """Legacy users endpoint."""
    body = await request.json()
    
    # Bug 1: Stack trace on very long username
    if "username" in body and len(str(body["username"])) > 1000:
        raise Exception(f"Username too long: {len(str(body['username']))}")
    
    # Bug 2: Error on negative age
    if "age" in body and body["age"] < 0:
        return JSONResponse(
            status_code=500,
            content={"error": f"Invalid age: {body['age']}", "traceback": "Validation error at line 42"}
        )
    
    # Bug 3: Injection vulnerability
    if "username" in body and ("'" in str(body["username"]) or "<script>" in str(body["username"])):
        return JSONResponse(
            status_code=500,
            content={"error": f"SQL injection detected: {body['username']}", "traceback": "at line 42"}
        )
    
    return {"id": 1, "username": body.get("username", "test"), "email": body.get("email", "test@test.com")}

@app.post("/orders")
async def create_order(request: Request):
    """Legacy orders endpoint."""
    body = await request.json()
    
    # Bug 1: Division by zero
    if "user_id" in body and body["user_id"] == 0:
        total = 100 / body["user_id"]  # This will crash
    
    # Bug 2: Null pointer on empty items
    if "items" in body and not body["items"]:
        item = body["items"][0]  # This will crash
    
    # Bug 3: Stack overflow on too many items
    if "items" in body and len(body["items"]) > 100:
        raise Exception(f"Too many items: {len(body['items'])}")
    
    return {"id": 1, "status": "created"}

if __name__ == "__main__":
    print("🚀 Starting Universal Test Server...")
    print("📡 Available endpoints:")
    print("   - POST /auth/register")
    print("   - POST /auth/login") 
    print("   - GET /products")
    print("   - GET /products/{id}")
    print("   - GET /cart")
    print("   - POST /cart/items")
    print("   - POST /checkout")
    print("   - GET /orders")
    print("   - GET /orders/{id}")
    print("   - GET /addresses")
    print("   - POST /addresses")
    print("   - POST /users (legacy)")
    print("   - POST /orders (legacy)")
    print("🐛 All endpoints have intentional bugs for fuzzing!")
    print("🌐 Server running on http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
