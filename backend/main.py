from fastapi import FastAPI, Request , Form , Depends 
from fastapi.templating import Jinja2Templates 
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from datetime import date , datetime

from backend.db import get_db , engine ,Base
from backend.models import User, Expense

Base.metadata.create_all(bind=engine)

app = FastAPI()

templates = Jinja2Templates(directory="frontend")
app.mount("/static", StaticFiles(directory="frontend/static"), name="static")


#password hashing 
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(password: str, hashed: str) -> bool:
    return pwd_context.verify(password, hashed)


#landing pages
@app.get("/", name = 'landing')
def home(request: Request):
    return templates.TemplateResponse(request= request,name="landing.html")

@app.get('/login' , name= 'login')
def login(request : Request):
    return templates.TemplateResponse(request= request , name= 'login.html')

@app.get("/register", name = "register")
def register(request :Request):
    return templates.TemplateResponse(request= request ,name= "register.html")


#register
@app.post("/register")
def register_submit(
    request : Request,
    name: str = Form(...),
    email: str = Form(... ,),
    password: str = Form(...,min_length=8),
    db: Session = Depends(get_db)
):
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        return templates.TemplateResponse(
            request=request,
            name = "register.html",
            context= {"error" : "email already registered"}

        )
    new_user = User(
        name = name,
        email= email,
        password = hash_password(password))
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return RedirectResponse(url="/login", status_code=303) # redirect to login page 

#login
@app.post("/login")
def login_user(
    request : Request,
    email: str = Form(...),
    password: str = Form(...),
    db : Session = Depends(get_db)
):
    user = db.query(User).filter(User.email == email).first()

    if not user or not verify_password(password, user.password):
        return templates.TemplateResponse(
            request = request,
            name = "login.html",
            context = {"error":"Invalid email or password"}
        )
    
    return RedirectResponse(url=f"/dashboard?user_id={user.id}", status_code=303)

#dasshboard
@app.get("/dashboard", name = "dashboard")
def dashboard(request: Request, user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        return RedirectResponse(url="/login", status_code=303)

    expenses = db.query(Expense).filter(Expense.user_id == user_id).order_by(Expense.date.desc()).all()

    total = sum(e.amount for e in expenses)

    category_totals = {}
    for e in expenses:
        category_totals[e.category] = category_totals.get(e.category, 0) + e.amount

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "user": user,
            "expenses": expenses,
            "total": total,
            "category_totals": category_totals,
        }
    )


@app.get("/add-expense", name="add_expense")
def add_expense_page(request: Request, user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    return templates.TemplateResponse(
        request=request,
        name="add_expense.html",
        context={"user": user, "user_id": user_id, "today": date.today()}
    )

#add expense
@app.post("/add-expense")
def add_expense_submit(
    request: Request,
    user_id: int = Form(...),
    amount: float = Form(...),
    category: str = Form(...),
    description: str = Form(""),
    date: str = Form(...),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    try:
        date_obj = datetime.strptime(date, "%Y-%m-%d").date()
    except ValueError:
        return {"error": "Invalid date format. Please use YYYY-MM-DD."}
    
    new_expense = Expense(
        user_id=user_id,
        amount=amount,
        category=category,
        description=description,
        date=date_obj
    )
    db.add(new_expense)
    db.commit()

    return RedirectResponse(url=f"/dashboard?user_id={user_id}", status_code=303)


@app.get("/edit-expense/{expense_id}", name="edit_expense")
def edit_expense_page(request: Request, expense_id: int, user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not expense or expense.user_id != user_id:
        return RedirectResponse(url=f"/dashboard?user_id={user_id}", status_code=303)

    return templates.TemplateResponse(
        request=request,
        name="edit_expense.html",
        context={"user": user, "user_id": user_id, "expense": expense}
    )


@app.get("/logout", name="logout")
def logout(request: Request):
    return RedirectResponse(url="/login", status_code=303)

#edit expenses
@app.post("/edit-expense/{expense_id}")
def edit_expense_submit(
    request: Request,
    expense_id: int,
    user_id: int = Form(...),
    amount: float = Form(...),
    category: str = Form(...),
    description: str = Form(""),
    date: str = Form(...),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not expense or expense.user_id != user_id:
        return RedirectResponse(url=f"/dashboard?user_id={user_id}", status_code=303)
    try:
        date_obj = datetime.strptime(date, "%Y-%m-%d").date()
    except ValueError:
        date_obj = expense.date

    expense.amount = amount
    expense.category = category
    expense.description = description
    expense.date = date_obj
    db.commit()

    return RedirectResponse(url=f"/dashboard?user_id={user_id}", status_code=303)

#delete expenses
@app.post("/delete-expense/{expense_id}")
def delete_expense(
    request: Request,
    expense_id: int,
    user_id: int = Form(...),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not expense or expense.user_id != user_id:
        return RedirectResponse(url=f"/dashboard?user_id={user_id}", status_code=303)

    db.delete(expense)
    db.commit()

    return RedirectResponse(url=f"/dashboard?user_id={user_id}", status_code=303)