import csv
import io
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

load_dotenv()

from database import init_db, insert_inspection, update_human_decision, get_all_inspections
from ai_engine import analyze_product_image

app = FastAPI(title="3E Kalite Kontrol PoC")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    init_db()

class DecisionRequest(BaseModel):
    decision: str
    final_defect_type: str
    operator_note: str = ""

@app.post("/api/analyze")
@app.post("/api/anlyze")
async def anlayze_endpoint(
    serial_number: str = Form(...),
    product_group: str = Form(...),
    file: UploadFile = File(...),
):
    try:
        image_bytes = await file.read()
        mime_type = file.content_type or "image/jpeg"
        ai_result = analyze_product_image(image_bytes, mime_type, product_group)

        record_payload = {
            "serial_number": serial_number,
            "product_group": product_group,
            "image_name": file.filename,
            **ai_result,
        }
        record_id = insert_inspection(record_payload)
        return {"record_id": record_id, **ai_result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/records/{record_id}/decision")
def save_decision(record_id: int, req: DecisionRequest):
    update_human_decision(record_id, req.decision, req.final_defect_type, req.operator_note)
    return {"status": "ok", "record_id": record_id}

@app.get("/api/records")
def list_records():
    return get_all_inspections()

@app.get("/api/export/csv")
def export_csv():
    records = get_all_inspections()
    output = io.StringIO()
    if records:
        writer = csv.DictWriter(output, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=erp_kalite_raporu.csv"}
    )

static_dir = Path("static")
if static_dir.is_dir():
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/")
def serve_ui():
    index_path = static_dir / "index.html"
    if not index_path.is_file():
        raise HTTPException(status_code=404, detail="UI is not configured")
    return FileResponse(index_path)
