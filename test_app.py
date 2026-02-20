from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def root():
    return {"message": "Study Bot is working!"}
