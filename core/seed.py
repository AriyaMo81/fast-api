from sqlalchemy import insert

from .database_test import SessionLocal, Base, engine
from .models import User

# -----------------------------
# Sample data for Bulk Insert
# -----------------------------

users = [
    {
        "first_name": "Ali",
        "last_name": "Ahmadi",
        "email": "ali1@gmail.com",
        "hashed_password": "hash1",
        "is_active": True,
    },
    {
        "first_name": "Reza",
        "last_name": "Mohammadi",
        "email": "reza@gmail.com",
        "hashed_password": "hash2",
        "is_active": True,
    },
    {
        "first_name": "Sara",
        "last_name": "Karimi",
        "email": "sara@gmail.com",
        "hashed_password": "hash3",
        "is_active": True,
    },
    {
        "first_name": "Mohammad",
        "last_name": "Rostami",
        "email": "mohammad@gmail.com",
        "hashed_password": "hash4",
        "is_active": False,
    },
]


# -----------------------------
# Create database tables
# -----------------------------


def create_tables():
    Base.metadata.create_all(bind=engine)
    print("Tables created successfully!")


# -----------------------------
# Normal Insert
# -----------------------------


def create_user():
    db = SessionLocal()

    try:
        # Check duplicate email
        existing_user = db.query(User).filter(User.email == "ali@gmail.com").first()

        if existing_user:
            print("User already exists!")
            return

        user = User(
            first_name="Ali",
            last_name="Ahmadi",
            email="ali@gmail.com",
            hashed_password="hashed_password_here",
            is_active=True,
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        print(f"User created successfully: {user.id}")

    except Exception as e:
        db.rollback()
        print(f"Error creating user: {e}")

    finally:
        db.close()


# -----------------------------
# Bulk Insert
# -----------------------------


def bulk_insert_users():
    db = SessionLocal()

    try:
        # Find existing emails
        emails = [user["email"] for user in users]

        existing_emails = {
            email
            for (email,) in db.query(User.email).filter(User.email.in_(emails)).all()
        }

        # Remove duplicate users
        new_users = [user for user in users if user["email"] not in existing_emails]

        if not new_users:
            print("All users already exist!")
            return

        # Bulk Insert
        db.execute(insert(User), new_users)
        db.commit()

        print(f"{len(new_users)} users inserted successfully!")

    except Exception as e:
        db.rollback()
        print(f"Bulk insert error: {e}")

    finally:
        db.close()


# -----------------------------
# Read Users with Filter and All
# -----------------------------


def read_users():
    db = SessionLocal()

    try:
        users = db.query(User).filter(User.is_active.is_(True)).all()

        if not users:
            print("No users found!")
            return

        print("\n========== USERS ==========\n")

        for user in users:
            print(f"ID: {user.id}")
            print(f"First Name: {user.first_name}")
            print(f"Last Name: {user.last_name}")
            print(f"Email: {user.email}")
            print(f"Active: {user.is_active}")
            print("---------------------------")

        print(f"Total users: {len(users)}")

        return users

    except Exception as e:
        print(f"Error reading users: {e}")
        return []

    finally:
        db.close()

        # -----------------------------


# Update User
# -----------------------------


def update_user(email, new_status):
    db = SessionLocal()

    try:
        updated_rows = (
            db.query(User)
            .filter(User.email == email)
            .update({User.is_active: new_status}, synchronize_session="fetch")
        )

        db.commit()

        if updated_rows:
            print(f"{updated_rows} user(s) updated successfully!")
        else:
            print("User not found!")

    except Exception as e:
        db.rollback()
        print(f"Error updating user: {e}")

    finally:
        db.close()


# -----------------------------
# Delete User
# -----------------------------


def delete_user():
    db = SessionLocal()

    try:
        deleted_rows = (
            db.query(User)
            .filter(User.email == "ali  @gmail.com")
            .delete(synchronize_session="fetch")
        )

        db.commit()

        if deleted_rows:
            print(f"{deleted_rows} user deleted successfully!")
        else:
            print("User not found!")

    except Exception as e:
        db.rollback()
        print(f"Error deleting user: {e}")

    finally:
        db.close()


# -----------------------------
# Main
# -----------------------------

if __name__ == "__main__":

    create_tables()

    create_user()

    bulk_insert_users()

    # Update user
    update_user("ali1@gmail.com", False)

    delete_user()

    read_users()
