import random
from faker import Faker
from app import create_app
from models import db, User, Expense

fake = Faker()
app = create_app()

def seed_database():
    with app.app_context():
        Expense.query.delete()
        User.query.delete()
        db.session.commit()

        alice = User(username="alice")
        alice.set_password("password123")

        bob = User(username="bob")
        bob.set_password("password123")

        db.session.add_all([alice, bob])
        db.session.commit()

        categories = ["Food", "Transport", "Utilities", "Entertainment", "Groceries"]
        alice_expenses = [
            Expense(
                title=fake.bs().capitalize(),
                amount=round(random.uniform(150.0, 4500.0), 2),
                category=random.choice(categories),
                date=fake.date_between(start_date="-30d", end_date="today").isoformat(),
                user_id=alice.id,
            )
            for _ in range(15)
        ]

        bob_expenses = [
            Expense(
                title="Bob's Private Fiber Bill",
                amount=3500.00,
                category="Utilities",
                date="2026-12-10",
                user_id=bob.id,
            ),
            Expense(
                title="Bob's Coffee",
                amount=450.00,
                category="Food",
                date="2026-12-12",
                user_id=bob.id,
            ),
        ]

        db.session.add_all(alice_expenses + bob_expenses)
        db.session.commit()
        print("Database seeded: alice (15 expenses) and bob (2 expenses).")

if __name__ == "__main__":
    seed_database()
