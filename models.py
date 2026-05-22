from sqlalchemy import Column, Integer, String, Boolean
from database import Base

class BasicAccount(Base):
    # 1. 실제 PostgreSQL에 있는 테이블 이름과 매칭
    __tablename__ = "basic" 

    # 2. 각 컬럼을 파이썬 변수로 1:1 매칭
    id = Column(Integer, primary_key=True, index=True)
    user_name = Column(String)
    consumption_list = Column(String)  # 텍스트 형태의 소비 목록
    financial_goal = Column(String)    # 예: "최신 노트북"
    goal_amount = Column(Integer)      # 예: 2000000 (200만원)
    progress = Column(Integer)         # 진행도 (%)
    is_success = Column(Boolean, default=False) # 성공 여부