# schemas.py
from pydantic import BaseModel

# 외부에서 가계부 데이터를 보낼 때 지켜야 하는 '통신 규격'입니다.
class BasicCreate(BaseModel):
    user_name: str
    consumption_list: str
    financial_goal: str
    goal_amount: int
    progress: int
    is_success: bool