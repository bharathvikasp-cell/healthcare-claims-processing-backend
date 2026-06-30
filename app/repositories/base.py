from sqlalchemy.orm import Session
from sqlalchemy import select, func

class Repository:
    def __init__(self, db: Session):
        self.db = db

    def page(self, model, limit: int, offset: int, *filters):
        stmt = select(model).where(*filters).limit(limit).offset(offset)
        count_stmt = select(func.count()).select_from(model).where(*filters)
        return list(self.db.scalars(stmt)), int(self.db.scalar(count_stmt) or 0)
