from datetime import datetime, timedelta
from pathlib import Path
<<<<<<< HEAD
import hashlib, hmac, secrets, re

from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, String, Integer, DateTime, ForeignKey, Float, Boolean, select
=======
import hashlib, hmac, secrets

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from sqlalchemy import create_engine, String, Integer, DateTime, ForeignKey, select
>>>>>>> 2c928cea9dba27234a01f6d840b8af0831759edd
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker, Session, relationship

BASE = Path(__file__).resolve().parent
DATABASE_URL = "sqlite:///./cafeos.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

class Base(DeclarativeBase): pass

class Cafe(Base):
    __tablename__ = "cafes"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    slug: Mapped[str] = mapped_column(String(140), unique=True, index=True)
    owner_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(256), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    sessions: Mapped[list["LoginSession"]] = relationship(back_populates="cafe", cascade="all, delete-orphan")

class LoginSession(Base):
    __tablename__ = "login_sessions"
    id: Mapped[int] = mapped_column(primary_key=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    cafe_id: Mapped[int] = mapped_column(ForeignKey("cafes.id", ondelete="CASCADE"))
    expires_at: Mapped[datetime] = mapped_column(DateTime)
    cafe: Mapped[Cafe] = relationship(back_populates="sessions")

<<<<<<< HEAD
class MenuItem(Base):
    __tablename__ = "menu_items"
    id: Mapped[int] = mapped_column(primary_key=True)
    cafe_id: Mapped[int] = mapped_column(ForeignKey("cafes.id"), index=True)
    name: Mapped[str] = mapped_column(String(140), nullable=False)
    description: Mapped[str] = mapped_column(String(500), default="")
    category: Mapped[str] = mapped_column(String(80), default="General")
    price: Mapped[float] = mapped_column(Float, nullable=False)
    available: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class CafeTable(Base):
    __tablename__ = "cafe_tables"
    id: Mapped[int] = mapped_column(primary_key=True)
    cafe_id: Mapped[int] = mapped_column(ForeignKey("cafes.id"), index=True)
    label: Mapped[str] = mapped_column(String(40), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    cafe_id: Mapped[int] = mapped_column(ForeignKey("cafes.id"), index=True)
    table_id: Mapped[int | None] = mapped_column(ForeignKey("cafe_tables.id"), nullable=True)
    order_number: Mapped[str] = mapped_column(String(24), index=True)
    customer_name: Mapped[str] = mapped_column(String(100), default="Guest")
    status: Mapped[str] = mapped_column(String(24), default="New")
    total: Mapped[float] = mapped_column(Float, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    items: Mapped[list["OrderItem"]] = relationship(back_populates="order", cascade="all, delete-orphan")

class OrderItem(Base):
    __tablename__ = "order_items"
    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"))
    menu_item_id: Mapped[int] = mapped_column(Integer)
    item_name: Mapped[str] = mapped_column(String(140))
    quantity: Mapped[int] = mapped_column(Integer)
    unit_price: Mapped[float] = mapped_column(Float)
    order: Mapped[Order] = relationship(back_populates="items")


class InventoryItem(Base):
    __tablename__ = "inventory_items"
    id: Mapped[int] = mapped_column(primary_key=True)
    cafe_id: Mapped[int] = mapped_column(ForeignKey("cafes.id"), index=True)
    name: Mapped[str] = mapped_column(String(140), nullable=False)
    unit: Mapped[str] = mapped_column(String(30), default="pcs")
    quantity: Mapped[float] = mapped_column(Float, default=0)
    low_stock_at: Mapped[float] = mapped_column(Float, default=5)
    unit_cost: Mapped[float] = mapped_column(Float, default=0)

class StaffMember(Base):
    __tablename__ = "staff_members"
    id: Mapped[int] = mapped_column(primary_key=True)
    cafe_id: Mapped[int] = mapped_column(ForeignKey("cafes.id"), index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    role: Mapped[str] = mapped_column(String(80), default="Staff")
    phone: Mapped[str] = mapped_column(String(30), default="")
    salary: Mapped[float] = mapped_column(Float, default=0)

class Expense(Base):
    __tablename__ = "expenses"
    id: Mapped[int] = mapped_column(primary_key=True)
    cafe_id: Mapped[int] = mapped_column(ForeignKey("cafes.id"), index=True)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    category: Mapped[str] = mapped_column(String(80), default="Other")
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(engine)
app = FastAPI(title="CafeOS API", version="0.2.0", description="CafeOS Phase 2 — menu, QR ordering and kitchen")
=======
Base.metadata.create_all(engine)
app = FastAPI(title="CafeOS API", version="0.1.0", description="CafeOS Phase 1 foundation")
>>>>>>> 2c928cea9dba27234a01f6d840b8af0831759edd
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
bearer = HTTPBearer(auto_error=False)

class RegisterInput(BaseModel):
    cafe_name: str
    owner_name: str
    email: str
    password: str
<<<<<<< HEAD
class LoginInput(BaseModel):
    email: str
    password: str
class MenuInput(BaseModel):
    name: str = Field(min_length=2, max_length=140)
    description: str = ""
    category: str = "General"
    price: float = Field(gt=0)
    available: bool = True
class TableInput(BaseModel):
    label: str = Field(min_length=1, max_length=40)
class OrderLine(BaseModel):
    menu_item_id: int
    quantity: int = Field(ge=1, le=30)
class PublicOrderInput(BaseModel):
    table_id: int | None = None
    customer_name: str = "Guest"
    items: list[OrderLine] = Field(min_length=1)
class StatusInput(BaseModel):
    status: str

class InventoryInput(BaseModel):
    name: str = Field(min_length=2, max_length=140)
    unit: str = "pcs"
    quantity: float = Field(ge=0)
    low_stock_at: float = Field(ge=0)
    unit_cost: float = Field(ge=0)
class StaffInput(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    role: str = "Staff"
    phone: str = ""
    salary: float = Field(ge=0)
class ExpenseInput(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    category: str = "Other"
    amount: float = Field(gt=0)

=======

class LoginInput(BaseModel):
    email: str
    password: str
>>>>>>> 2c928cea9dba27234a01f6d840b8af0831759edd

def db_session():
    db = SessionLocal()
    try: yield db
    finally: db.close()
<<<<<<< HEAD
=======

>>>>>>> 2c928cea9dba27234a01f6d840b8af0831759edd
def hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 240_000)
    return salt.hex() + "$" + digest.hex()
<<<<<<< HEAD
=======

>>>>>>> 2c928cea9dba27234a01f6d840b8af0831759edd
def verify_password(password: str, stored: str) -> bool:
    try:
        salt_hex, digest_hex = stored.split("$", 1)
        return hmac.compare_digest(hash_password(password, bytes.fromhex(salt_hex)).split("$",1)[1], digest_hex)
    except Exception: return False
<<<<<<< HEAD
def slugify(value: str) -> str:
    slug = "-".join("".join(c.lower() if c.isalnum() else " " for c in value).split())[:120]
    return slug or "my-cafe"
=======

def slugify(value: str) -> str:
    slug = "-".join("".join(c.lower() if c.isalnum() else " " for c in value).split())[:120]
    return slug or "my-cafe"

>>>>>>> 2c928cea9dba27234a01f6d840b8af0831759edd
def current_cafe(credentials: HTTPAuthorizationCredentials | None = Depends(bearer), db: Session = Depends(db_session)) -> Cafe:
    if not credentials: raise HTTPException(status_code=401, detail="Please sign in")
    token_hash = hashlib.sha256(credentials.credentials.encode()).hexdigest()
    session = db.scalar(select(LoginSession).where(LoginSession.token_hash == token_hash))
<<<<<<< HEAD
    if not session or session.expires_at < datetime.utcnow(): raise HTTPException(status_code=401, detail="Session expired. Please sign in again.")
    cafe = db.get(Cafe, session.cafe_id)
    if not cafe: raise HTTPException(status_code=401, detail="Account not found")
    return cafe
def issue_session(db: Session, cafe: Cafe) -> str:
    token = secrets.token_urlsafe(36)
    db.add(LoginSession(token_hash=hashlib.sha256(token.encode()).hexdigest(), cafe_id=cafe.id, expires_at=datetime.utcnow()+timedelta(days=7)))
    db.commit(); return token
def cafe_payload(cafe):
    return {"id":cafe.id,"name":cafe.name,"slug":cafe.slug,"owner_name":cafe.owner_name,"email":cafe.email}
def item_payload(x):
    return {"id":x.id,"name":x.name,"description":x.description,"category":x.category,"price":x.price,"available":x.available}
def order_payload(o):
    return {"id":o.id,"order_number":o.order_number,"table":o.table_id,"customer_name":o.customer_name,"status":o.status,"total":round(o.total,2),"created_at":o.created_at.isoformat(),"items":[{"name":i.item_name,"quantity":i.quantity,"unit_price":i.unit_price} for i in o.items]}

@app.get("/", response_class=HTMLResponse)
def home(): return (BASE / "static" / "index.html").read_text()
@app.post("/api/auth/register")
def register(data: RegisterInput, db: Session = Depends(db_session)):
    cafe_name, owner, email = data.cafe_name.strip(), data.owner_name.strip(), data.email.lower().strip()
    if len(cafe_name)<2 or len(owner)<2: raise HTTPException(422,"Please enter valid names")
    if "@" not in email or "." not in email.split("@")[-1]: raise HTTPException(422,"Please enter a valid email address")
    if len(data.password)<8: raise HTTPException(422,"Password must be at least 8 characters")
    if db.scalar(select(Cafe).where(Cafe.email==email)): raise HTTPException(409,"An account with this email already exists")
    base=slugify(cafe_name); slug=base; n=1
    while db.scalar(select(Cafe).where(Cafe.slug==slug)): n+=1; slug=f"{base}-{n}"
    cafe=Cafe(name=cafe_name,slug=slug,owner_name=owner,email=email,password_hash=hash_password(data.password))
    db.add(cafe); db.commit(); db.refresh(cafe)
    return {"access_token":issue_session(db,cafe),"token_type":"bearer","cafe":cafe_payload(cafe)}
@app.post("/api/auth/login")
def login(data: LoginInput, db: Session=Depends(db_session)):
    cafe=db.scalar(select(Cafe).where(Cafe.email==data.email.lower().strip()))
    if not cafe or not verify_password(data.password,cafe.password_hash): raise HTTPException(401,"Incorrect email or password")
    return {"access_token":issue_session(db,cafe),"token_type":"bearer","cafe":cafe_payload(cafe)}
@app.get("/api/auth/me")
def me(cafe:Cafe=Depends(current_cafe)):
    return {**cafe_payload(cafe),"created_at":cafe.created_at.isoformat()}
@app.post("/api/auth/logout")
def logout(credentials:HTTPAuthorizationCredentials|None=Depends(bearer),db:Session=Depends(db_session)):
    if credentials:
        h=hashlib.sha256(credentials.credentials.encode()).hexdigest(); s=db.scalar(select(LoginSession).where(LoginSession.token_hash==h))
        if s: db.delete(s); db.commit()
    return {"message":"Signed out"}
@app.get("/api/health")
def health(): return {"status":"ok","product":"CafeOS","phase":2}
@app.get("/api/dashboard")
def dashboard(cafe:Cafe=Depends(current_cafe),db:Session=Depends(db_session)):
    return {"welcome":cafe.owner_name,"cafe_name":cafe.name,"slug":cafe.slug,"menu_items":db.query(MenuItem).filter_by(cafe_id=cafe.id).count(),"tables":db.query(CafeTable).filter_by(cafe_id=cafe.id).count(),"orders_today":db.query(Order).filter(Order.cafe_id==cafe.id,Order.created_at>=datetime.utcnow().replace(hour=0,minute=0,second=0,microsecond=0)).count()}

# Menu management — all records are scoped to the signed-in café.
@app.get("/api/menu")
def list_menu(cafe:Cafe=Depends(current_cafe),db:Session=Depends(db_session)):
    return [item_payload(x) for x in db.scalars(select(MenuItem).where(MenuItem.cafe_id==cafe.id).order_by(MenuItem.category,MenuItem.name)).all()]
@app.post("/api/menu")
def create_menu(data:MenuInput,cafe:Cafe=Depends(current_cafe),db:Session=Depends(db_session)):
    x=MenuItem(cafe_id=cafe.id,name=data.name.strip(),description=data.description.strip(),category=data.category.strip() or "General",price=data.price,available=data.available)
    db.add(x); db.commit(); db.refresh(x); return item_payload(x)
@app.put("/api/menu/{item_id}")
def update_menu(item_id:int,data:MenuInput,cafe:Cafe=Depends(current_cafe),db:Session=Depends(db_session)):
    x=db.scalar(select(MenuItem).where(MenuItem.id==item_id,MenuItem.cafe_id==cafe.id))
    if not x: raise HTTPException(404,"Menu item not found")
    for k,v in data.model_dump().items(): setattr(x,k,v)
    db.commit(); db.refresh(x); return item_payload(x)
@app.delete("/api/menu/{item_id}")
def delete_menu(item_id:int,cafe:Cafe=Depends(current_cafe),db:Session=Depends(db_session)):
    x=db.scalar(select(MenuItem).where(MenuItem.id==item_id,MenuItem.cafe_id==cafe.id))
    if not x: raise HTTPException(404,"Menu item not found")
    db.delete(x); db.commit(); return {"message":"Menu item deleted"}

# Tables and QR menu links.
@app.get("/api/tables")
def list_tables(cafe:Cafe=Depends(current_cafe),db:Session=Depends(db_session)):
    return [{"id":t.id,"label":t.label,"menu_url":f"/c/{cafe.slug}?table={t.id}"} for t in db.scalars(select(CafeTable).where(CafeTable.cafe_id==cafe.id).order_by(CafeTable.id)).all()]
@app.post("/api/tables")
def create_table(data:TableInput,cafe:Cafe=Depends(current_cafe),db:Session=Depends(db_session)):
    if db.scalar(select(CafeTable).where(CafeTable.cafe_id==cafe.id,CafeTable.label==data.label.strip())): raise HTTPException(409,"This table already exists")
    t=CafeTable(cafe_id=cafe.id,label=data.label.strip()); db.add(t); db.commit(); db.refresh(t)
    return {"id":t.id,"label":t.label,"menu_url":f"/c/{cafe.slug}?table={t.id}"}
@app.delete("/api/tables/{table_id}")
def delete_table(table_id:int,cafe:Cafe=Depends(current_cafe),db:Session=Depends(db_session)):
    t=db.scalar(select(CafeTable).where(CafeTable.id==table_id,CafeTable.cafe_id==cafe.id))
    if not t: raise HTTPException(404,"Table not found")
    if db.scalar(select(Order).where(Order.table_id==t.id)): raise HTTPException(409,"This table has order history and cannot be deleted")
    db.delete(t); db.commit(); return {"message":"Table deleted"}

# Customer-facing menu and ordering. No account is required to browse or place an order.
@app.get("/c/{slug}",response_class=HTMLResponse)
def public_menu(slug:str):
    page=(BASE/"static"/"customer.html").read_text()
    return page.replace("__CAFE_SLUG__",slug)
@app.get("/api/public/{slug}/menu")
def public_menu_data(slug:str,db:Session=Depends(db_session)):
    cafe=db.scalar(select(Cafe).where(Cafe.slug==slug))
    if not cafe: raise HTTPException(404,"Café not found")
    items=db.scalars(select(MenuItem).where(MenuItem.cafe_id==cafe.id,MenuItem.available==True).order_by(MenuItem.category,MenuItem.name)).all()
    tables=db.scalars(select(CafeTable).where(CafeTable.cafe_id==cafe.id)).all()
    return {"cafe":cafe.name,"items":[item_payload(x) for x in items],"tables":[{"id":t.id,"label":t.label} for t in tables]}
@app.post("/api/public/{slug}/orders")
def place_order(slug:str,data:PublicOrderInput,db:Session=Depends(db_session)):
    cafe=db.scalar(select(Cafe).where(Cafe.slug==slug))
    if not cafe: raise HTTPException(404,"Café not found")
    if data.table_id and not db.scalar(select(CafeTable).where(CafeTable.id==data.table_id,CafeTable.cafe_id==cafe.id)): raise HTTPException(400,"Invalid table")
    ids=[line.menu_item_id for line in data.items]
    if len(ids)!=len(set(ids)): raise HTTPException(400,"Please combine duplicate menu items")
    items=[]; total=0.0
    for line in data.items:
        item=db.scalar(select(MenuItem).where(MenuItem.id==line.menu_item_id,MenuItem.cafe_id==cafe.id,MenuItem.available==True))
        if not item: raise HTTPException(400,"One or more menu items are unavailable")
        items.append((item,line.quantity)); total+=item.price*line.quantity
    order=Order(cafe_id=cafe.id,table_id=data.table_id,order_number="C"+secrets.token_hex(3).upper(),customer_name=data.customer_name.strip()[:100] or "Guest",status="New",total=round(total,2))
    db.add(order); db.flush()
    for item,qty in items: db.add(OrderItem(order_id=order.id,menu_item_id=item.id,item_name=item.name,quantity=qty,unit_price=item.price))
    db.commit(); db.refresh(order)
    return {"message":"Order placed","order":order_payload(order)}

# Kitchen display and order status controls.
@app.get("/api/orders")
def list_orders(cafe:Cafe=Depends(current_cafe),db:Session=Depends(db_session)):
    orders=db.scalars(select(Order).where(Order.cafe_id==cafe.id).order_by(Order.created_at.desc()).limit(100)).all()
    return [order_payload(o) for o in orders]
@app.patch("/api/orders/{order_id}/status")
def update_order_status(order_id:int,data:StatusInput,cafe:Cafe=Depends(current_cafe),db:Session=Depends(db_session)):
    allowed={"New","Preparing","Ready","Served","Cancelled"}
    if data.status not in allowed: raise HTTPException(422,"Invalid order status")
    order=db.scalar(select(Order).where(Order.id==order_id,Order.cafe_id==cafe.id))
    if not order: raise HTTPException(404,"Order not found")
    order.status=data.status; db.commit(); db.refresh(order); return order_payload(order)
@app.get("/api/kitchen/summary")
def kitchen_summary(cafe:Cafe=Depends(current_cafe),db:Session=Depends(db_session)):
    active=db.scalars(select(Order).where(Order.cafe_id==cafe.id,Order.status.in_(["New","Preparing","Ready"])).order_by(Order.created_at)).all()
    return [order_payload(o) for o in active]


# Phase 3 — inventory, staff, expenses and analytics. Every query is café-scoped.
@app.get("/api/inventory")
def inventory_list(cafe:Cafe=Depends(current_cafe),db:Session=Depends(db_session)):
    rows=db.scalars(select(InventoryItem).where(InventoryItem.cafe_id==cafe.id).order_by(InventoryItem.name)).all()
    return [{"id":x.id,"name":x.name,"unit":x.unit,"quantity":x.quantity,"low_stock_at":x.low_stock_at,"unit_cost":x.unit_cost,"low_stock":x.quantity<=x.low_stock_at} for x in rows]
@app.post("/api/inventory")
def inventory_create(data:InventoryInput,cafe:Cafe=Depends(current_cafe),db:Session=Depends(db_session)):
    x=InventoryItem(cafe_id=cafe.id,**data.model_dump()); db.add(x); db.commit(); db.refresh(x); return {"id":x.id,"name":x.name}
@app.put("/api/inventory/{item_id}")
def inventory_update(item_id:int,data:InventoryInput,cafe:Cafe=Depends(current_cafe),db:Session=Depends(db_session)):
    x=db.scalar(select(InventoryItem).where(InventoryItem.id==item_id,InventoryItem.cafe_id==cafe.id))
    if not x: raise HTTPException(404,"Inventory item not found")
    for k,v in data.model_dump().items(): setattr(x,k,v)
    db.commit(); return {"message":"Inventory updated"}
@app.delete("/api/inventory/{item_id}")
def inventory_delete(item_id:int,cafe:Cafe=Depends(current_cafe),db:Session=Depends(db_session)):
    x=db.scalar(select(InventoryItem).where(InventoryItem.id==item_id,InventoryItem.cafe_id==cafe.id))
    if not x: raise HTTPException(404,"Inventory item not found")
    db.delete(x); db.commit(); return {"message":"Deleted"}
@app.get("/api/staff")
def staff_list(cafe:Cafe=Depends(current_cafe),db:Session=Depends(db_session)):
    rows=db.scalars(select(StaffMember).where(StaffMember.cafe_id==cafe.id).order_by(StaffMember.name)).all()
    return [{"id":x.id,"name":x.name,"role":x.role,"phone":x.phone,"salary":x.salary} for x in rows]
@app.post("/api/staff")
def staff_create(data:StaffInput,cafe:Cafe=Depends(current_cafe),db:Session=Depends(db_session)):
    x=StaffMember(cafe_id=cafe.id,**data.model_dump()); db.add(x); db.commit(); return {"message":"Staff member added"}
@app.delete("/api/staff/{staff_id}")
def staff_delete(staff_id:int,cafe:Cafe=Depends(current_cafe),db:Session=Depends(db_session)):
    x=db.scalar(select(StaffMember).where(StaffMember.id==staff_id,StaffMember.cafe_id==cafe.id))
    if not x: raise HTTPException(404,"Staff member not found")
    db.delete(x); db.commit(); return {"message":"Deleted"}
@app.get("/api/expenses")
def expense_list(cafe:Cafe=Depends(current_cafe),db:Session=Depends(db_session)):
    rows=db.scalars(select(Expense).where(Expense.cafe_id==cafe.id).order_by(Expense.created_at.desc()).limit(200)).all()
    return [{"id":x.id,"title":x.title,"category":x.category,"amount":x.amount,"created_at":x.created_at.isoformat()} for x in rows]
@app.post("/api/expenses")
def expense_create(data:ExpenseInput,cafe:Cafe=Depends(current_cafe),db:Session=Depends(db_session)):
    x=Expense(cafe_id=cafe.id,**data.model_dump()); db.add(x); db.commit(); return {"message":"Expense recorded"}
@app.delete("/api/expenses/{expense_id}")
def expense_delete(expense_id:int,cafe:Cafe=Depends(current_cafe),db:Session=Depends(db_session)):
    x=db.scalar(select(Expense).where(Expense.id==expense_id,Expense.cafe_id==cafe.id))
    if not x: raise HTTPException(404,"Expense not found")
    db.delete(x); db.commit(); return {"message":"Deleted"}
@app.get("/api/analytics")
def analytics(cafe:Cafe=Depends(current_cafe),db:Session=Depends(db_session)):
    start=datetime.utcnow().replace(hour=0,minute=0,second=0,microsecond=0)
    month=start.replace(day=1)
    today_orders=db.scalars(select(Order).where(Order.cafe_id==cafe.id,Order.created_at>=start,Order.status!="Cancelled")).all()
    month_orders=db.scalars(select(Order).where(Order.cafe_id==cafe.id,Order.created_at>=month,Order.status!="Cancelled")).all()
    today_exp=sum(x.amount for x in db.scalars(select(Expense).where(Expense.cafe_id==cafe.id,Expense.created_at>=start)).all())
    month_exp=sum(x.amount for x in db.scalars(select(Expense).where(Expense.cafe_id==cafe.id,Expense.created_at>=month)).all())
    return {"today_sales":round(sum(x.total for x in today_orders),2),"today_expenses":round(today_exp,2),"today_estimated_profit":round(sum(x.total for x in today_orders)-today_exp,2),"month_sales":round(sum(x.total for x in month_orders),2),"month_expenses":round(month_exp,2),"month_estimated_profit":round(sum(x.total for x in month_orders)-month_exp,2),"today_orders":len(today_orders),"month_orders":len(month_orders)}
=======
    if not session or session.expires_at < datetime.utcnow():
        raise HTTPException(status_code=401, detail="Session expired. Please sign in again.")
    cafe = db.get(Cafe, session.cafe_id)
    if not cafe: raise HTTPException(status_code=401, detail="Account not found")
    return cafe

def issue_session(db: Session, cafe: Cafe) -> str:
    token = secrets.token_urlsafe(36)
    db.add(LoginSession(token_hash=hashlib.sha256(token.encode()).hexdigest(), cafe_id=cafe.id, expires_at=datetime.utcnow()+timedelta(days=7)))
    db.commit()
    return token

@app.get("/", response_class=HTMLResponse)
def home(): return (BASE / "static" / "index.html").read_text()

@app.post("/api/auth/register")
def register(data: RegisterInput, db: Session = Depends(db_session)):
    cafe_name, owner, email = data.cafe_name.strip(), data.owner_name.strip(), data.email.lower().strip()
    if len(cafe_name) < 2 or len(owner) < 2: raise HTTPException(422, "Please enter valid names")
    if "@" not in email or "." not in email.split("@")[-1]: raise HTTPException(422, "Please enter a valid email address")
    if len(data.password) < 8: raise HTTPException(422, "Password must be at least 8 characters")
    if db.scalar(select(Cafe).where(Cafe.email == email)): raise HTTPException(409, "An account with this email already exists")
    slug_base, slug, n = slugify(cafe_name), slugify(cafe_name), 1
    while db.scalar(select(Cafe).where(Cafe.slug == slug)):
        n += 1; slug = f"{slug_base}-{n}"
    cafe = Cafe(name=cafe_name, slug=slug, owner_name=owner, email=email, password_hash=hash_password(data.password))
    db.add(cafe); db.commit(); db.refresh(cafe)
    return {"access_token": issue_session(db, cafe), "token_type":"bearer", "cafe": {"id":cafe.id,"name":cafe.name,"slug":cafe.slug,"owner_name":cafe.owner_name,"email":cafe.email}}

@app.post("/api/auth/login")
def login(data: LoginInput, db: Session = Depends(db_session)):
    cafe = db.scalar(select(Cafe).where(Cafe.email == data.email.lower().strip()))
    if not cafe or not verify_password(data.password, cafe.password_hash): raise HTTPException(401, "Incorrect email or password")
    return {"access_token":issue_session(db,cafe),"token_type":"bearer","cafe":{"id":cafe.id,"name":cafe.name,"slug":cafe.slug,"owner_name":cafe.owner_name,"email":cafe.email}}

@app.get("/api/auth/me")
def me(cafe: Cafe = Depends(current_cafe)):
    return {"id":cafe.id,"name":cafe.name,"slug":cafe.slug,"owner_name":cafe.owner_name,"email":cafe.email,"created_at":cafe.created_at.isoformat()}

@app.post("/api/auth/logout")
def logout(credentials: HTTPAuthorizationCredentials | None = Depends(bearer), db: Session = Depends(db_session)):
    if credentials:
        token_hash = hashlib.sha256(credentials.credentials.encode()).hexdigest()
        session = db.scalar(select(LoginSession).where(LoginSession.token_hash == token_hash))
        if session: db.delete(session); db.commit()
    return {"message":"Signed out"}

@app.get("/api/health")
def health(): return {"status":"ok","product":"CafeOS","phase":1}

@app.get("/api/dashboard")
def dashboard(cafe: Cafe = Depends(current_cafe)):
    return {"welcome":cafe.owner_name,"cafe_name":cafe.name,"slug":cafe.slug,"phase":"Foundation","modules":{"account":"ready","tenant_isolation":"ready","menu":"phase 2","orders":"phase 2","kitchen":"phase 2","billing":"phase 2"}}
>>>>>>> 2c928cea9dba27234a01f6d840b8af0831759edd
