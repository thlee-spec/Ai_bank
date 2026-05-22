from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# 1. 접속 주소 설정 (이게 바로 '전화번호'입니다)
# 구조: postgresql://[사용자이름]:[비밀번호]@[호스트]:[포트]/[DB이름]
SQLALCHEMY_DATABASE_URL = "postgresql://postgres:4200@localhost:5432/Ai_bank"

# 2. 엔진 생성 (실제 통신을 담당하는 '엔진')
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# 3. 세션 생성기 (DB와 한 번 대화할 때마다 열리는 '창구')
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 4. 베이스 클래스 (나중에 DB 테이블을 만들 때 기준이 되는 '틀')
Base = declarative_base()