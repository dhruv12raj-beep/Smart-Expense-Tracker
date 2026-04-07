from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

app = FastAPI()

templates = Jinja2Templates(directory="frontend")

app.mount("/static", StaticFiles(directory="frontend/static"), name="static")

@app.get("/", name = 'landing')
def home(request: Request):
    return templates.TemplateResponse(request= request,name="landing.html")

@app.get('/login' , name= 'login')
def login(request : Request):
    return templates.TemplateResponse(request= request , name= 'login.html')

@app.get("/register", name = "register")
def register(request :Request):
    return templates.TemplateResponse(request= request ,name= "register.html")


