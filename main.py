from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
import models
import schemas  # 1. 방금 만든 schemas 파일을 불러옵니다.
from database import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 2. 진짜 외부 데이터를 동적으로 받아들이는 입구(Endpoint)를 만듭니다.
# (item: schemas.BasicCreate) <- 이 부분이 외부에서 보낸 JSON 데이터를 낚아채는 역할을 합니다.
@app.post("/basic")
def create_record(item: schemas.BasicCreate, db: Session = Depends(get_db)):
    
    # 3. 받아온 데이터(item)를 파이썬 딕셔너리로 풀어서 DB 모델 칸에 쏙쏙 매칭합니다.
    # **item.dict()는 {"user_name": "...", "goal_amount": ...} 형태를 풀어헤쳐 주는 마법입니다.
    new_data = models.BasicAccount(**item.dict()) 
    
    # 4. DB에 영구 저장합니다.
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    
    return {"status": "성공!", "saved_data": new_data}

## 기능 : get
@app.get("/basic")
def read_records(db: Session = Depends(get_db)):
    
    # db.query(models.BasicAccount) -> "BasicAccount 테이블에서"
    # .all() -> "데이터를 전부(all) 긁어와라"라는 뜻입니다.
    records = db.query(models.BasicAccount).all()
    
    # 긁어온 데이터를 파이썬이 알아서 JSON 리스트로 포장해서 내보냅니다.
    return records


## 기능 : 특정 데이터만 get
# 주소창에 /basic/1, /basic/2 처럼 {record_id} 번호를 동적으로 받겠다는 뜻입니다.
@app.get("/basic/{record_id}")
def read_single_record(record_id: int, db: Session = Depends(get_db)):
    
    # DB에서 BasicAccount 테이블을 뒤지는데, 
    # id 컬럼 값이 우리가 주소창에 넣은 record_id와 일치하는 것(.filter)을 찾습니다.
    # .first()는 그 중 가장 먼저 찾아진 딱 '한 개'만 가져오라는 뜻입니다.
    record = db.query(models.BasicAccount).filter(models.BasicAccount.id == record_id).first()
    
    # 만약 주소창에 999번처럼 없는 번호를 입력했다면, 에러 메시지를 보여줍니다.
    if record is None:
        return {"error": f"{record_id}번 가계부 내역을 찾을 수 없습니다."}
        
    return record


## 삭제와 수정
from fastapi import HTTPException # 에러 처리를 위한 도구를 가져옵니다.

# 1. Update (수정): 보통 HTTP 신호에서는 PUT이나 PATCH 방식을 씁니다.
@app.put("/basic/{record_id}")
def update_record(record_id: int, item: schemas.BasicCreate, db: Session = Depends(get_db)):
    
    # [단계 A] 수정할 대상 가계부를 콕 집어 가져옵니다.
    db_record = db.query(models.BasicAccount).filter(models.BasicAccount.id == record_id).first()
    
    if db_record is None:
        raise HTTPException(status_code=404, detail=f"{record_id}번 가계부를 찾을 수 없습니다.")
        
    # [단계 B] 사용자가 Postman Body에 새로 적어 보낸 내용물(item)로 기존 데이터를 덮어씁니다.
    db_record.user_name = item.user_name
    db_record.consumption_list = item.consumption_list
    db_record.financial_goal = item.financial_goal
    db_record.goal_amount = item.goal_amount
    db_record.progress = item.progress
    db_record.is_success = item.is_success
    
    # [단계 C] DB에 최종 반영합니다.
    db.commit()
    db.refresh(db_record)
    
    return {"status": "수정 성공!", "updated_data": db_record}


# 2. Delete (삭제): HTTP 신호에서 DELETE 방식을 씁니다.
@app.delete("/basic/{record_id}")
def delete_record(record_id: int, db: Session = Depends(get_db)):
    
    # [단계 A] 삭제할 대상 가계부를 콕 집어 가져옵니다.
    db_record = db.query(models.BasicAccount).filter(models.BasicAccount.id == record_id).first()
    
    if db_record is None:
        raise HTTPException(status_code=404, detail=f"{record_id}번 가계부를 찾을 수 없습니다.")
        
    # [단계 B] DB 격리실에서 이 데이터를 삭제(delete)하라고 명령합니다.
    db.delete(db_record)
    db.commit() # 확정 도장 쾅!
    
    return {"status": f"{record_id}번 가계부 내역이 완전히 삭제되었습니다."}