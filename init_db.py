from db import engine
import resume_analyzer.models as models   # 🔥 VERY IMPORTANT (loads User & Report)

from db import Base

print("Tables before create:", Base.metadata.tables)

Base.metadata.create_all(bind=engine)

print("✅ Tables created!")