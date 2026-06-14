from fastapi import FastAPI 
from fastapi.middleware.cors import CORSMiddleware 
from app.api.endpoints import router 
 
app = FastAPI(title="Smart Expense Tracker") 
 
app.add_middleware( 
    CORSMiddleware, 
    allow_origins=["*"], 
    allow_credentials=True, 
    allow_methods=["*"], 
    allow_headers=["*"], 
) 
 
app.include_router(router, prefix="/api") 
 
@app.get("/") 
def root(): 
    return {"message": "Smart Expense Tracker API Running"} 
 
if __name__ == "__main__": 
    import uvicorn 
