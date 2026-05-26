from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from .database import get_db
from .utils.csv_parser import parse_csv, save_rows
from .routers import auth as auth_router
from .dependencies import get_current_user, require_role

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Include authentication router
app.include_router(auth_router.router, prefix="/auth", tags=["auth"])

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.post("/importar")
async def importar_csv(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(require_role(["admin"]))
):
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Arquivo deve ser CSV")
    content = await file.read()
    rows = parse_csv(content)
    try:
        import_id = await save_rows(rows, db)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    return {"importacao_id": import_id, "status": "completed"}



