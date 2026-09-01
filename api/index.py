from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def home():
    return {"message": "YouTube Comment Analysis API is running!"} 
