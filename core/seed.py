from sqlalchemy import insert

from .database_test import SessionLocal, Base, engine

from .models import User, Address, UserProfile, Post, Comment
from .schemas import CommentCreateSchema, CommentResponseSchema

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

        user = db.query(User).filter(User.email == user_email).first()

        if not user:
            print("User not found!")
            return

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

            address = Address(**address_data)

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
# Read Users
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

        deleted_addresses = (
            db.query(Address)
            .filter(Address.user_id == user.id)
            .delete(synchronize_session=False)
        )

        db.delete(user)

        db.commit()

        print(f"User deleted successfully! " f"Removed addresses: {deleted_addresses}")

    except Exception as e:

        db.rollback()

        print(f"Error deleting user: {e}")

    finally:

        db.close()


# =====================================
# Seed User Profile
# =====================================


def seed_user_profile():

    db = SessionLocal()

    try:

        user = db.query(User).filter(User.email == "ali@gmail.com").first()

        if not user:
            print("User not found!")
            return

        if user.profile:
            print("User already has a profile!")
            return

        profile = UserProfile(
            bio="Python Backend Developer", phone="09120000000", avatar="ali.png"
        )

        user.profile = profile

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
# Test Comment Relationships
# =====================================


def test_comment_relationships():

    # Create tables if they don't exist
    create_tables()

    db = SessionLocal()

    try:

        # =================================
        # 1. Create Test Users
        # =================================

        ali = db.query(User).filter(User.email == "test_ali@example.com").first()

        if not ali:

            ali = User(
                first_name="Ali",
                last_name="Test",
                email="test_ali@example.com",
                hashed_password="test",
            )

            db.add(ali)

        sara = db.query(User).filter(User.email == "test_sara@example.com").first()

        if not sara:

            sara = User(
                first_name="Sara",
                last_name="Test",
                email="test_sara@example.com",
                hashed_password="test",
            )

            db.add(sara)

        db.flush()

        # =================================
        # 2. Create Root Comment
        # =================================

        comment1 = Comment(content="This is a root comment", user=ali)

        db.add(comment1)

        db.flush()

        # =================================
        # 3. Validate Create Schema
        # =================================

        reply_data = CommentCreateSchema(
            content="This is first reply", user_id=sara.id, parent_id=comment1.id
        )

        # =================================
        # 4. Create First Reply
        # =================================

        comment2 = Comment(content=reply_data.content, user=sara, parent=comment1)

        db.add(comment2)

        db.flush()

        # =================================
        # 5. Create Nested Reply
        # =================================

        comment3 = Comment(content="This is second reply", user=ali, parent=comment2)

        db.add(comment3)

        db.flush()

        # =================================
        # 6. Test Parent Relationship
        # =================================

        assert comment1.parent is None

        assert comment2.parent.id == comment1.id

        assert comment3.parent.id == comment2.id

        print("Parent relationship: OK")

        # =================================
        # 7. Test Replies Relationship
        # =================================

        assert len(comment1.replies) == 1

        assert len(comment2.replies) == 1

        assert len(comment3.replies) == 0

        print("Replies relationship: OK")

        # =================================
        # 8. Test User Relationship
        # =================================

        assert comment1.user.first_name == "Ali"

        assert comment2.user.first_name == "Sara"

        print("User relationship: OK")

        # =================================
        # 9. Test Database Persistence
        # =================================

        root_id = comment1.id

        db.expire_all()

        saved_comment = db.query(Comment).filter(Comment.id == root_id).first()

        assert saved_comment is not None

        assert saved_comment.replies[0].replies[0].content == "This is second reply"

        print("Database relationship: OK")

        # =================================
        # 10. Test Response Schema
        # =================================

        response = CommentResponseSchema.model_validate(saved_comment)

        assert response.id == root_id

        assert len(response.replies) == 1

        assert len(response.replies[0].replies) == 1

        print("Response Schema: OK")

        # =================================
        # Final Result
        # =================================

        print("\nAll tests passed successfully!")

    except Exception as e:

        db.rollback()

        print("Test failed:", e)

        raise

    finally:

        # Remove test records
        db.rollback()

        db.close()


# =====================================
# Test Post & Comment Relationships
# =====================================


def test_post_comment_relationships():

    # Create tables if they don't exist
    create_tables()

    db = SessionLocal()

    try:

        # =================================
        # 1. Create Test Users
        # =================================

        ali = db.query(User).filter(User.email == "test_ali@example.com").first()

        if not ali:

            ali = User(
                first_name="Ali",
                last_name="Test",
                email="test_ali@example.com",
                hashed_password="test",
            )

            db.add(ali)
            db.flush()

        sara = db.query(User).filter(User.email == "test_sara@example.com").first()

        if not sara:

            sara = User(
                first_name="Sara",
                last_name="Test",
                email="test_sara@example.com",
                hashed_password="test",
            )

            db.add(sara)
            db.flush()

        # =================================
        # 2. Create Post
        # =================================

        post = Post(
            title="Self Referencing Tutorial", content="This is a test post", user=ali
        )

        db.add(post)
        db.flush()

        print("Post created successfully")

        # =================================
        # 3. Create Root Comment
        # =================================

        comment1 = Comment(content="This is the root comment", user=ali, post=post)

        db.add(comment1)
        db.flush()

        # =================================
        # 4. Validate Comment Schema
        # =================================

        reply_data = CommentCreateSchema(
            content="This is the first reply",
            user_id=sara.id,
            post_id=post.id,
            parent_id=comment1.id,
        )

        # =================================
        # 5. Create First Reply
        # =================================

        comment2 = Comment(
            content=reply_data.content, user=sara, post=post, parent=comment1
        )

        db.add(comment2)
        db.flush()

        # =================================
        # 6. Create Nested Reply
        # =================================

        comment3 = Comment(
            content="This is the second reply", user=ali, post=post, parent=comment2
        )

        db.add(comment3)
        db.flush()

        # =================================
        # 7. Test User -> Post
        # =================================

        assert post.user.id == ali.id

        print("User -> Post: OK")

        # =================================
        # 8. Test Post -> Comments
        # =================================

        assert len(post.comments) == 3

        print("Post -> Comments: OK")

        # =================================
        # 9. Test Comment -> Post
        # =================================

        assert comment1.post.id == post.id
        assert comment2.post.id == post.id
        assert comment3.post.id == post.id

        print("Comment -> Post: OK")

        # =================================
        # 10. Test Parent Relationship
        # =================================

        assert comment1.parent is None

        assert comment2.parent.id == comment1.id

        assert comment3.parent.id == comment2.id

        print("Parent relationship: OK")

        # =================================
        # 11. Test Replies Relationship
        # =================================

        assert len(comment1.replies) == 1

        assert len(comment2.replies) == 1

        assert len(comment3.replies) == 0

        print("Replies relationship: OK")

        # =================================
        # 12. Test User -> Comments
        # =================================

        assert comment1.user.id == ali.id

        assert comment2.user.id == sara.id

        print("User -> Comments: OK")

        # =================================
        # 13. Test Response Schema
        # =================================

        response = CommentResponseSchema.model_validate(comment1)

        assert response.id == comment1.id

        assert len(response.replies) == 1

        assert len(response.replies[0].replies) == 1

        print("Comment Schema: OK")

        # =================================
        # 14. Save All Data
        # =================================

        db.commit()

        print("All data committed successfully!")

        # =================================
        # 15. Test Database Persistence
        # =================================

        db.expire_all()

        saved_post = db.query(Post).filter(Post.id == post.id).first()

        assert saved_post is not None

        assert len(saved_post.comments) == 3

        print("Database persistence: OK")

        # =================================
        # Final Result
        # =================================

        print("\nAll tests passed successfully!")

    except Exception as e:

        db.rollback()

        print("Test failed:", e)

        raise

    finally:

        db.close()


# =====================================
# Main
# =====================================


def main():

    create_tables()

    create_user()

    bulk_insert_users()

    seed_addresses("ali@gmail.com")

    update_user("ali1@gmail.com", False)

    read_users()

    # delete_user("mohammad@gmail.com")

    seed_user_profile()


if __name__ == "__main__":

    main()
