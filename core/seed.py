from sqlalchemy import insert

from .database_test import SessionLocal, Base, engine
from .models import User, Address, UserProfile

# =====================================
# Sample data for Bulk Insert
# =====================================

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


# =====================================
# Create Tables
# =====================================


def create_tables():
    Base.metadata.create_all(bind=engine)
    print("Tables created successfully!")


# =====================================
# Normal Insert - Create User
# =====================================


def create_user():
    db = SessionLocal()

    try:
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


# =====================================
# Bulk Insert Users
# =====================================


def bulk_insert_users():
    db = SessionLocal()

    try:
        emails = [user["email"] for user in users]

        existing_emails = {
            email
            for (email,) in db.query(User.email).filter(User.email.in_(emails)).all()
        }

        new_users = [user for user in users if user["email"] not in existing_emails]

        if not new_users:
            print("All users already exist!")
            return

        db.execute(insert(User), new_users)
        db.commit()

        print(f"{len(new_users)} users inserted successfully!")

    except Exception as e:
        db.rollback()
        print(f"Bulk insert error: {e}")

    finally:
        db.close()


# =====================================
# Seed Addresses - One to Many
# =====================================


def seed_addresses(user_email="ali@gmail.com"):
    db = SessionLocal()

    try:
        # Find user
        user = db.query(User).filter(User.email == user_email).first()

        if not user:
            print("User not found!")
            return

        # Address data
        addresses = [
            {
                "city": "Karaj",
                "state": "Alborz",
                "zip_code": "2002",
            },
            {
                "city": "Hashtgerd",
                "state": "Alborz",
                "zip_code": "3003",
            },
            {
                "city": "Abyek",
                "state": "Qazvin",
                "zip_code": "4004",
            },
        ]

        inserted_count = 0

        for address_data in addresses:

            # Check duplicate address
            existing_address = (
                db.query(Address)
                .filter(
                    Address.user_id == user.id,
                    Address.city == address_data["city"],
                    Address.state == address_data["state"],
                    Address.zip_code == address_data["zip_code"],
                )
                .first()
            )

            if existing_address:
                continue

            # Create address
            address = Address(**address_data)

            # Connect address to user
            user.addresses.append(address)

            inserted_count += 1

        db.commit()

        print(f"{inserted_count} addresses inserted successfully!")

    except Exception as e:
        db.rollback()
        print(f"Address seed error: {e}")

    finally:
        db.close()


# =====================================
# Read Users with Filter and All
# =====================================


def read_users():
    db = SessionLocal()

    try:
        users_result = db.query(User).filter(User.is_active.is_(True)).all()

        if not users_result:
            print("No users found!")
            return

        print("\n========== USERS ==========\n")

        for user in users_result:

            print(f"ID: {user.id}")
            print(f"First Name: {user.first_name}")
            print(f"Last Name: {user.last_name}")
            print(f"Email: {user.email}")
            print(f"Active: {user.is_active}")

            print("Addresses:")

            for address in user.addresses:
                print(
                    f"  City: {address.city} | "
                    f"State: {address.state} | "
                    f"Zip: {address.zip_code}"
                )

            print("---------------------------")

        print(f"Total users: {len(users_result)}")

        return users_result

    except Exception as e:
        print(f"Error reading users: {e}")
        return []

    finally:
        db.close()


# =====================================
# Update User
# =====================================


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


# =====================================
# Delete User
# =====================================


def delete_user(email):
    db = SessionLocal()

    try:
        user = db.query(User).filter(User.email == email).first()

        if not user:
            print("User not found!")
            return

        # Delete user's addresses first
        deleted_addresses = (
            db.query(Address)
            .filter(Address.user_id == user.id)
            .delete(synchronize_session=False)
        )

        # Delete user
        db.delete(user)

        db.commit()

        print(f"User deleted successfully! " f"Removed addresses: {deleted_addresses}")

    except Exception as e:
        db.rollback()
        print(f"Error deleting user: {e}")

    finally:
        db.close()


def seed_user_profile():

    db = SessionLocal()

    try:

        # Find user
        user = db.query(User).filter(User.email == "ali@gmail.com").first()

        if not user:
            print("User not found!")
            return

        # Check existing profile
        if user.profile:
            print("User already has a profile!")
            return

        # Create profile
        profile = UserProfile(
            bio="Python Backend Developer", phone="09120000000", avatar="ali.png"
        )

        # Connect profile to user
        user.profile = profile

        # Save changes
        db.commit()

        db.refresh(profile)

        print("Profile created successfully!")

        print("Profile ID:", profile.id)
        print("User ID:", profile.user_id)
        print("Bio:", profile.bio)

    except Exception as e:

        db.rollback()
        print("Error:", e)

    finally:

        db.close()


# =====================================
# Main
# =====================================


def main():

    create_tables()

    # Create one user
    create_user()

    # Bulk insert users
    bulk_insert_users()

    # Seed addresses for Ali
    seed_addresses("ali@gmail.com")

    # Update user status
    update_user("ali1@gmail.com", False)

    # Read active users and their addresses
    read_users()

    # Delete a user (optional)
    # Uncomment to execute:
    # delete_user("mohammad@gmail.com")
    seed_user_profile()


if __name__ == "__main__":
    main()
