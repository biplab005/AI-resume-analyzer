from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "mysql+pymysql://3ZEqLhHKbaCMNa2.root:ehJDi28Ciuf4PQb8@gateway01.ap-southeast-1.prod.alicloud.tidbcloud.com:4000/test"

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    connect_args={
        "ssl_ca": "E:/PracticePython/isrgrootx1.pem"
    }
)

SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

try:
    with engine.connect() as conn:
        print("✅ Connected!")
except Exception as e:
    print("❌ Error:", e)