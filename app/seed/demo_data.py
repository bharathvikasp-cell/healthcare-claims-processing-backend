from datetime import date
from app.db.session import SessionLocal
from app.models import Base
from app.db.session import engine
from app.models.user import User
from app.models.provider import Provider
from app.models.member import Member
from app.core.security import hash_password

DEMO_PASSWORD = "StrongPass123!"

def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if not db.query(User).filter_by(email="admin@claims.demo").first():
            db.add_all([
                User(email="admin@claims.demo", full_name="Claims Admin", hashed_password=hash_password(DEMO_PASSWORD), role="admin"),
                User(email="processor@claims.demo", full_name="Claims Processor", hashed_password=hash_password(DEMO_PASSWORD), role="claims_processor"),
                User(email="auditor@claims.demo", full_name="Claims Auditor", hashed_password=hash_password(DEMO_PASSWORD), role="auditor"),
            ])
        if not db.query(Provider).first():
            db.add_all([
                Provider(npi="1234567890", name="North Texas Orthopedic Group", specialty="Orthopedics", network_status="in_network", tax_id="75-1234567"),
                Provider(npi="1987654321", name="Vernon Family Clinic", specialty="Primary Care", network_status="in_network", tax_id="75-7654321"),
            ])
        if not db.query(Member).first():
            db.add_all([
                Member(member_number="MBR-10001", first_name="Ana", last_name="Rivera", date_of_birth=date(1987, 4, 12), plan_code="PPO-GOLD", coverage_active=True),
                Member(member_number="MBR-10002", first_name="James", last_name="Patel", date_of_birth=date(1979, 9, 3), plan_code="HMO-SILVER", coverage_active=False),
            ])
        db.commit()
    finally:
        db.close()

if __name__ == "__main__":
    seed(); print("Seed data loaded. Demo login: processor@claims.demo / StrongPass123!")
