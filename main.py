from fastapi import FastAPI

# instancia de FastApi
app = FastAPI()


@app.get("/")
async def root():
    return {"message": "Hello World"}