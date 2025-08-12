#!/usr/bin/env python3
"""
Create a default admin user for DocuShield
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db import SessionLocal
from app.repositories.user_repo import UserRepository

def create_default_admin():
    """Create a default admin user"""
    print("DocuShield Default Admin User Creation")
    print("=" * 40)
    
    # Default admin credentials
    username = "admin"
    email = "admin@docushield.com"
    password = "admin123"
    
    try:
        db = SessionLocal()
        user_repo = UserRepository(db)
        
        # Check if admin already exists
        if user_repo.username_exists(username):
            print(f"✅ Admin user '{username}' already exists")
            return
        
        # Create admin user
        user = user_repo.create_user(
            username=username,
            email=email,
            password=password,
            is_admin=True
        )
        
        print(f"✅ Admin user created successfully!")
        print(f"   Username: {username}")
        print(f"   Email: {email}")
        print(f"   Password: {password}")
        print(f"   Admin: Yes")
        print("\n🔐 You can now login with these credentials")
        print("⚠️  Remember to change the password after first login!")
        
    except Exception as e:
        print(f"❌ Error creating admin user: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    create_default_admin() 