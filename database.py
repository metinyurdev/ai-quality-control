import sqlite3
from datetime import datetime
from typing import List, Dict, Any

DB_PATH = "qc_inspection.db"

def init_db():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS inspections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            serial_number TEXT NOT NULL,
            product_group TEXT NOT NULL,
            image_name TEXT,
            ai_has_defect BOOLEAN,
            ai_defect_type TEXT,
            ai_severity TEXT,
            ai_confidence REAL,
            ai_finding TEXT,
            human_decision TEXT DEFAULT 'Onay Bekliyor',
            human_defect_type TEXT,
            operator_note TEXT,
            created_at TEXT
        )
    ''')
    
    conn.commit()
    conn.close()

def insert_inspection(data: Dict[str, Any]) -> int:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO inspections (
            serial_number, product_group, image_name, ai_has_defect, ai_defect_type, ai_severity, ai_confidence, ai_finding, human_decision, human_defect_type, operator_note, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        data['serial_number'],
        data['product_group'],
        data.get('image_name', "ornek_gorsel.png"),
        data['has_defect'],
        data['defect_type'],
        data['severity'],
        data['confidence_score'],
        data['finding_summary'],
        "Onay Bekliyor",
        data['defect_type'],
        "",
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    record_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return record_id

def update_human_decision(record_id: int, decision: str, final_defect_type: str, note: str):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE inspections
        SET human_decision = ?, human_defect_type = ?, operator_note = ?
        WHERE id = ?
    ''', (decision, final_defect_type, note, record_id))
    conn.commit()
    conn.close()

def get_all_inspections() -> List[Dict[str, Any]]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM inspections ORDER BY id DESC')
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows