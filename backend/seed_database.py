"""
Database seeding script for development.
Run this after migrations to populate the database with sample data.
"""
import os
import sys
from datetime import datetime, timedelta
from passlib.context import CryptContext

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import SessionLocal, engine
from app.core.database import Base
from app.models import (
    User, Lawyer, UserRole,
    Client, ClientType,
    Case, CaseType, CaseStatus, PriorityLevel,
    CaseEvent, EventType,
    LegalPrecedent
)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def seed_database():
    db = SessionLocal()
    
    try:
        print("Seeding database...")
        
        # Create tables
        Base.metadata.create_all(bind=engine)
        
        # Check if already seeded
        if db.query(User).first():
            print("Database already seeded. Skipping...")
            return
        
        # Create users
        print("Creating users...")
        admin_user = User(
            email="admin@lawfirm.com",
            hashed_password=get_password_hash("admin123"),
            first_name="Admin",
            last_name="User",
            role=UserRole.ADMIN,
            is_active=True
        )
        
        partner_user = User(
            email="partner@lawfirm.com",
            hashed_password=get_password_hash("lawyer123"),
            first_name="Jane",
            last_name="Partner",
            role=UserRole.PARTNER,
            is_active=True
        )
        
        associate_user = User(
            email="associate@lawfirm.com",
            hashed_password=get_password_hash("lawyer123"),
            first_name="John",
            last_name="Associate",
            role=UserRole.ASSOCIATE,
            is_active=True
        )
        
        paralegal_user = User(
            email="paralegal@lawfirm.com",
            hashed_password=get_password_hash("lawyer123"),
            first_name="Sarah",
            last_name="Paralegal",
            role=UserRole.PARALEGAL,
            is_active=True
        )
        
        db.add_all([admin_user, partner_user, associate_user, paralegal_user])
        db.flush()
        
        # Create lawyer profiles
        print("Creating lawyer profiles...")
        lawyer1 = Lawyer(
            user_id=partner_user.id,
            bar_number="BAR-2005-001",
            specialization="Corporate Law",
            hourly_rate=45000,  # $450/hr in cents
            years_experience=18,
            bio="Senior partner specializing in M&A and corporate governance",
            cases_active_count=12,
            cases_total_count=245,
            win_rate=85
        )
        
        lawyer2 = Lawyer(
            user_id=associate_user.id,
            bar_number="BAR-2015-042",
            specialization="Civil Litigation",
            hourly_rate=27500,  # $275/hr in cents
            years_experience=8,
            bio="Associate focusing on contract disputes and civil litigation",
            cases_active_count=8,
            cases_total_count=67,
            win_rate=72
        )
        
        db.add_all([lawyer1, lawyer2])
        db.flush()
        
        # Create clients
        print("Creating clients...")
        clients = [
            Client(
                name="Acme Corporation",
                client_type=ClientType.CORPORATE,
                email="legal@acme.com",
                phone="555-0101",
                address="123 Business Ave",
                city="New York",
                state="NY",
                zip_code="10001",
                conflict_check_status="cleared",
                engagement_letter_signed=True,
                notes="Long-term corporate client"
            ),
            Client(
                name="John Smith",
                client_type=ClientType.INDIVIDUAL,
                email="john.smith@email.com",
                phone="555-0102",
                address="456 Residential St",
                city="Los Angeles",
                state="CA",
                zip_code="90001",
                conflict_check_status="cleared",
                engagement_letter_signed=True,
                notes="Personal injury case"
            ),
            Client(
                name="TechStart Inc",
                client_type=ClientType.CORPORATE,
                email="legal@techstart.io",
                phone="555-0103",
                address="789 Innovation Blvd",
                city="San Francisco",
                state="CA",
                zip_code="94105",
                conflict_check_status="pending",
                engagement_letter_signed=False,
                notes="Startup requiring IP protection"
            ),
            Client(
                name="Maria Garcia",
                client_type=ClientType.INDIVIDUAL,
                email="maria.g@email.com",
                phone="555-0104",
                address="321 Family Lane",
                city="Miami",
                state="FL",
                zip_code="33101",
                conflict_check_status="cleared",
                engagement_letter_signed=True,
                notes="Family law matter"
            ),
            Client(
                name="Global Shipping Ltd",
                client_type=ClientType.CORPORATE,
                email="legal@globalship.com",
                phone="555-0105",
                address="555 Port Authority Way",
                city="Seattle",
                state="WA",
                zip_code="98101",
                conflict_check_status="cleared",
                engagement_letter_signed=True,
                notes="Maritime law client"
            ),
        ]
        
        db.add_all(clients)
        db.flush()
        
        # Create cases
        print("Creating cases...")
        cases = [
            Case(
                case_number="CASE-2026-00001",
                title="Smith v. MegaCorp Industries",
                description="Breach of contract dispute regarding software licensing agreement",
                case_type=CaseType.CONTRACT,
                status=CaseStatus.ACTIVE,
                priority_level=PriorityLevel.HIGH,
                open_date=datetime.utcnow() - timedelta(days=45),
                client_id=clients[1].id,  # John Smith
                assigned_lawyer_id=lawyer2.id,
                court_jurisdiction="U.S. District Court, S.D.N.Y.",
                judge_name="Hon. Sarah Johnson",
                financial_value=2500000,
                opposing_party_name="MegaCorp Industries",
                opposing_counsel_name="Dewey & Cheatham LLP",
                predicted_outcome="favorable_settlement",
                win_probability=75.5,
                risk_score=35,
                tags=["software", "licensing", "breach"]
            ),
            Case(
                case_number="CASE-2026-00002",
                title="Acme Corp Merger Review",
                description="Regulatory review of proposed merger with Beta Technologies",
                case_type=CaseType.CORPORATE,
                status=CaseStatus.PENDING,
                priority_level=PriorityLevel.URGENT,
                open_date=datetime.utcnow() - timedelta(days=30),
                client_id=clients[0].id,  # Acme Corporation
                assigned_lawyer_id=lawyer1.id,
                court_jurisdiction="SEC",
                financial_value=50000000,
                opposing_party_name="Federal Trade Commission",
                opposing_counsel_name="DOJ Antitrust Division",
                tags=["merger", "antitrust", "regulatory"]
            ),
            Case(
                case_number="CASE-2026-00003",
                title="Garcia Family Trust Establishment",
                description="Creation of family trust and estate planning documents",
                case_type=CaseType.FAMILY,
                status=CaseStatus.ACTIVE,
                priority_level=PriorityLevel.MEDIUM,
                open_date=datetime.utcnow() - timedelta(days=14),
                client_id=clients[3].id,  # Maria Garcia
                assigned_lawyer_id=lawyer1.id,
                court_jurisdiction="Miami-Dade County Probate Court",
                financial_value=50000,
                tags=["estate", "trust", "family"]
            ),
            Case(
                case_number="CASE-2026-00004",
                title="TechStart IP Portfolio Review",
                description="Comprehensive review and filing of patent applications",
                case_type=CaseType.INTELLECTUAL_PROPERTY,
                status=CaseStatus.DISCOVERY,
                priority_level=PriorityLevel.HIGH,
                open_date=datetime.utcnow() - timedelta(days=60),
                client_id=clients[2].id,  # TechStart Inc
                assigned_lawyer_id=lawyer2.id,
                court_jurisdiction="USPTO",
                financial_value=150000,
                tags=["patent", "ip", "technology"]
            ),
            Case(
                case_number="CASE-2026-00005",
                title="Global Shipping v. Port Authority",
                description="Dispute over harbor fees and access rights",
                case_type=CaseType.CIVIL,
                status=CaseStatus.NEGOTIATION,
                priority_level=PriorityLevel.MEDIUM,
                open_date=datetime.utcnow() - timedelta(days=90),
                client_id=clients[4].id,  # Global Shipping
                assigned_lawyer_id=lawyer1.id,
                court_jurisdiction="U.S. District Court, W.D. WA",
                judge_name="Hon. Michael Chen",
                financial_value=1200000,
                opposing_party_name="Seattle Port Authority",
                opposing_counsel_name="Harborside Legal Group",
                predicted_outcome="trial_win",
                win_probability=65.0,
                risk_score=45,
                tags=["maritime", "fees", "access"]
            ),
            Case(
                case_number="CASE-2026-00006",
                title="People v. Johnson",
                description="Criminal defense for white-collar fraud allegations",
                case_type=CaseType.CRIMINAL,
                status=CaseStatus.DISCOVERY,
                priority_level=PriorityLevel.URGENT,
                open_date=datetime.utcnow() - timedelta(days=20),
                client_id=clients[1].id,
                assigned_lawyer_id=lawyer2.id,
                court_jurisdiction="Superior Court of California",
                judge_name="Hon. Patricia Williams",
                financial_value=0,
                opposing_party_name="State of California",
                opposing_counsel_name="District Attorney Office",
                tags=["criminal", "fraud", "defense"]
            ),
            Case(
                case_number="CASE-2026-00007",
                title="Acme Corp Employment Dispute",
                description="Wrongful termination claim from former executive",
                case_type=CaseType.EMPLOYMENT,
                status=CaseStatus.ACTIVE,
                priority_level=PriorityLevel.HIGH,
                open_date=datetime.utcnow() - timedelta(days=50),
                client_id=clients[0].id,
                assigned_lawyer_id=lawyer2.id,
                court_jurisdiction="California Superior Court",
                financial_value=800000,
                opposing_party_name="Robert Williams",
                opposing_counsel_name="Employment Justice LLP",
                predicted_outcome="settled",
                win_probability=80.0,
                risk_score=30,
                tags=["employment", "termination", "executive"]
            ),
            Case(
                case_number="CASE-2026-00008",
                title="TechStart v. CopyCat Inc",
                description="Copyright infringement and trade secret misappropriation",
                case_type=CaseType.INTELLECTUAL_PROPERTY,
                status=CaseStatus.ACTIVE,
                priority_level=PriorityLevel.URGENT,
                open_date=datetime.utcnow() - timedelta(days=25),
                client_id=clients[2].id,
                assigned_lawyer_id=lawyer1.id,
                court_jurisdiction="U.S. District Court, N.D. CA",
                judge_name="Hon. David Park",
                financial_value=5000000,
                opposing_party_name="CopyCat Inc",
                opposing_counsel_name="BigLaw Associates",
                tags=["copyright", "trade_secret", "infringement"]
            ),
        ]
        
        db.add_all(cases)
        db.flush()
        
        # Create case events
        print("Creating case events...")
        events = [
            CaseEvent(
                case_id=cases[0].id,
                event_type=EventType.HEARING,
                title="Motion Hearing",
                description="Hearing on motion to dismiss",
                event_date=datetime.utcnow() + timedelta(days=7),
                created_by=partner_user.id
            ),
            CaseEvent(
                case_id=cases[1].id,
                event_type=EventType.FILING,
                title="Merger Filing Deadline",
                description="Submit HSR filing to FTC",
                event_date=datetime.utcnow() + timedelta(days=3),
                created_by=partner_user.id
            ),
            CaseEvent(
                case_id=cases[3].id,
                event_type=EventType.DISCOVERY_DEADLINE,
                title="Document Production Due",
                description="Complete document production per schedule",
                event_date=datetime.utcnow() + timedelta(days=14),
                created_by=associate_user.id
            ),
            CaseEvent(
                case_id=cases[5].id,
                event_type=EventType.COURT_DEADLINE,
                title="Arraignment",
                description="Client arraignment on charges",
                event_date=datetime.utcnow() + timedelta(days=2),
                created_by=associate_user.id
            ),
            CaseEvent(
                case_id=cases[7].id,
                event_type=EventType.HEARING,
                title="Preliminary Injunction Hearing",
                description="Hearing on motion for preliminary injunction",
                event_date=datetime.utcnow() + timedelta(days=21),
                created_by=partner_user.id
            ),
        ]
        
        db.add_all(events)
        
        # Create legal precedents
        print("Creating legal precedents...")
        precedents = [
            LegalPrecedent(
                case_citation="450 U.S. 175 (1981)",
                case_name="Upjohn Co. v. United States",
                jurisdiction="Federal",
                court_level="U.S. Supreme Court",
                decision_date=datetime(1981, 1, 1),
                year=1981,
                summary="Attorney-client privilege extends to communications between company lawyers and employees",
                holding="The attorney-client privilege protects confidential communications made by company employees to counsel",
                practice_area="corporate",
                legal_topics=["attorney-client privilege", "corporate counsel"],
                outcome="favorable",
                source="CourtListener"
            ),
            LegalPrecedent(
                case_citation="391 U.S. 123 (1968)",
                case_name="Terry v. Ohio",
                jurisdiction="Federal",
                court_level="U.S. Supreme Court",
                decision_date=datetime(1968, 1, 1),
                year=1968,
                summary="Established the stop and frisk standard for police encounters",
                holding="Police may stop and frisk a person based on reasonable suspicion",
                practice_area="criminal",
                legal_topics=["constitutional law", "search and seizure", "Fourth Amendment"],
                outcome="favorable",
                source="CourtListener"
            ),
            LegalPrecedent(
                case_citation="159 F.R.D. 318 (E.D. Pa. 1994)",
                case_name="In re Domestic Air Transportation Antitrust Litigation",
                jurisdiction="E.D. Pennsylvania",
                court_level="District Court",
                decision_date=datetime(1994, 1, 1),
                year=1994,
                summary="Standards for protective orders in complex litigation",
                holding="Established framework for protective orders in antitrust cases",
                practice_area="civil",
                legal_topics=["discovery", "protective orders"],
                outcome="favorable",
                source="Caselaw Access Project"
            ),
        ]
        
        db.add_all(precedents)
        
        db.commit()
        print("Database seeded successfully!")
        
        print("\nDemo credentials:")
        print("  Admin: admin@lawfirm.com / admin123")
        print("  Partner: partner@lawfirm.com / lawyer123")
        print("  Associate: associate@lawfirm.com / lawyer123")
        print("  Paralegal: paralegal@lawfirm.com / lawyer123")
        
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
