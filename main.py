from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def home():
    return {"message": "AI Developer Exam Preparation"}

@app.get("/about")
def about():
    return {"message": "This is my first FastAPI application"}