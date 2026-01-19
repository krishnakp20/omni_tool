"""
Script to create an initial client in the database
Run this before the first user signs up
"""
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.client import Client


def create_client(name: str, domain: str = None):
    """Create a new client"""
    db: Session = SessionLocal()
    
    try:
        # Check if client already exists
        existing = db.query(Client).filter(Client.name == name).first()
        if existing:
            print(f"Client '{name}' already exists with ID: {existing.id}")
            return existing.id
        
        # Create new client
        client = Client(
            name=name,
            domain=domain,
            status="active"
        )
        
        db.add(client)
        db.commit()
        db.refresh(client)
        
        print(f"✅ Created client '{name}' with ID: {client.id}")
        print(f"   Use client_id={client.id} when signing up")
        return client.id
    
    except Exception as e:
        db.rollback()
        print(f"❌ Error creating client: {e}")
        return None
    finally:
        db.close()


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        name = sys.argv[1]
        domain = sys.argv[2] if len(sys.argv) > 2 else None
    else:
        name = "My Company"
        domain = "mycompany.com"
    
    client_id = create_client(name, domain)
    if client_id:
        print(f"\n📝 To sign up, use client_id={client_id}")



