from datetime import datetime, timedelta
from pathlib import Path
import hashlib, hmac, secrets

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from sqlalchemy import create_engine, String, Integer, DateTime, ForeignKey, select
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

Base.metadata.create_all(engine)
app = FastAPI(title="CafeOS API", version="0.1.0", description="CafeOS Phase 1 foundation")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
bearer = HTTPBearer(auto_error=False)

class RegisterInput(BaseModel):
    cafe_name: str
    owner_name: str
    email: str
    password: str

class LoginInput(BaseModel):
    email: str
    password: str

def db_session():
    db = SessionLocal()
    try: yield db
    finally: db.close()

def hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 240_000)
    return salt.hex() + "$" + digest.hex()

def verify_password(password: str, stored: str) -> bool:
    try:
        salt_hex, digest_hex = stored.split("$", 1)
        return hmac.compare_digest(hash_password(password, bytes.fromhex(salt_hex)).split("$",1)[1], digest_hex)
    except Exception: return False

def slugify(value: str) -> str:
    slug = "-".join("".join(c.lower() if c.isalnum() else " " for c in value).split())[:120]
    return slug or "my-cafe"

def current_cafe(credentials: HTTPAuthorizationCredentials | None = Depends(bearer), db: Session = Depends(db_session)) -> Cafe:
    if not credentials: raise HTTPException(status_code=401, detail="Please sign in")
    token_hash = hashlib.sha256(credentials.credentials.encode()).hexdigest()
    session = db.scalar(select(LoginSession).where(LoginSession.token_hash == token_hash))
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
