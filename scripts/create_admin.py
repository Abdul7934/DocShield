#!/usr/bin/env python3
"""
Script to create an admin user for DocuShield
"""

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.db import SessionLocal, init_db
from app.repositories.user_repo import UserRepository
from app.utils.validation import validate_email, validate_password, validate_username


def create_admin_user():
    """Create an admin user interactively"""
    print("DocuShield Admin User Creation")
    print("=" * 40)
    
    # Initialize database
    init_db()
    
    db = SessionLocal()
    try:
        user_repo = UserRepository(db)
        
        # Get user input
        username = input("Enter username: ").strip()
        email = input("Enter email: ").strip()
        password = input("Enter password: ").strip()
        confirm_password = input("Confirm password: ").strip()
        
        # Validation
        username_valid, username_msg = validate_username(username)
        if not username_valid:
            print(f"❌ Username error: {username_msg}")
            return False
        
        email_valid, email_msg = validate_email(email)
        if not email_valid:
            print(f"❌ Email error: {email_msg}")
            return False
        
        password_valid, password_msg = validate_password(password)
        if not password_valid:
            print(f"❌ Password error: {password_msg}")
            return False
        
        if password != confirm_password:
            print("❌ Passwords do not match")
            return False
        
        # Check if user already exists
        if user_repo.username_exists(username):
            print("❌ Username already exists")
            return False
        
        if user_repo.email_exists(email):
            print("❌ Email already exists")
            return False
        
        # Create admin user
        user = user_repo.create_user(
            username=username,
            email=email,
            password=password,
            is_admin=True
        )
        
        if user:
            print("✅ Admin user created successfully!")
            print(f"Username: {user.username}")
            print(f"Email: {user.email}")
            print(f"Admin: {user.is_admin}")
            return True
        else:
            print("❌ Failed to create admin user")
            return False
            
    finally:
        db.close()


if __name__ == "__main__":
    try:
        success = create_admin_user()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n❌ Operation cancelled")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1) 