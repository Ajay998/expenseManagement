from fastapi import FastAPI, Response, Request
from sqlalchemy import create_engine, Column, Integer, String,Float
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.declarative import declarative_base
from pydantic import BaseModel,Field
from datetime import datetime, date

DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database model
class Item(Base):
    __tablename__ = "expense_model"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    amount = Column(Float)
    category = Column(String)
    created_at: datetime = Field(default_factory=datetime.now)

    class Config:
        from_attributes = True

class ExpenseModel(BaseModel):
    id: int
    name: str
    amount: float
    category: str
    created_at: datetime = None

Base.metadata.create_all(bind=engine)


# Dependency to get the database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

app = FastAPI()
@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.post("/expenses/", response_model=ExpenseModel)
async def create_expense(request: Request, response: Response, expense:ExpenseModel, db: Session = next(get_db())):
    data = await request.json()
    name = data.get("name")
    amount = data.get("amount")
    category = data.get("category")

    if not all([name, amount, category]):
        response.status_code = 400
        return {"error": "Missing required fields"}

    new_item = Item(name=name, amount=amount, category=category)
    db.add(new_item)
    db.commit()
    db.refresh(new_item)

    return {"id": new_item.id, "name": new_item.name, "amount": new_item.amount, "category": new_item.category}

@app.get("/expenses/")
async def get_expense(db: Session = next(get_db())):
    items = db.query(Item).all()
    return {"id": items.id, "name": items.name, "amount": items.amount, "category": items.category}

@app.get("/expenses/month/{year}/{month}/")
async def filter_expense(month, year, db: Session = next(get_db())):
    items = db.query(Item).filter(created_at__month = month, created_at__year=year)
    return  {"id": items.id, "name": items.name, "amount": items.amount, "category": items.category}
