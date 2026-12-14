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

        wanjiku = User(username="wanjiku")
        wanjiku.set_password("pass1234")

        kamau = User(username="kamau")
        kamau.set_password("pass1234")

        db.session.add_all([wanjiku, kamau])
        db.session.commit()

        sample_items = [
            ("Naivas Supermarket Groceries", "Groceries", 2450.00),
            ("Kenya Power Prepaid Tokens", "Utilities", 1500.00),
            ("Java House Espresso & Pastry", "Food", 680.00),
            ("Uber Ride to Westlands", "Transport", 850.00),
            ("Safaricom Monthly Airtime Bundle", "Utilities", 1000.00),
            ("Carrefour Fresh Produce", "Groceries", 1920.50),
            ("IMAX Movie Ticket Two Rivers", "Entertainment", 1400.00),
            ("TotalEnergies Fuel Top-Up", "Transport", 3200.00),
            ("Artcaffe Lunch Meeting", "Food", 1650.00),
            ("Nairobi Water Monthly Bill", "Utilities", 950.00),
            ("Quickmart Household Supplies", "Groceries", 1340.00),
            ("Super Metro Commute Pass", "Transport", 500.00),
            ("Kilimani Pharmacy Essentials", "Health", 1120.00),
            ("weekend Nyama Choma Dinner", "Food", 2100.00),
            ("Showmax Monthly Subscription", "Entertainment", 750.00),
        ]

        wanjiku_expenses = [
            Expense(
                title=title,
                amount=amount,
                category=category,
                date=fake.date_between(start_date="-30d", end_date="today").isoformat(),
                user_id=wanjiku.id,
            )
            for title, category, amount in sample_items
        ]

        kamau_expenses = [
            Expense(
                title="Kamau's Zuku Home Fiber",
                amount=2999.00,
                category="Utilities",
                date="2026-12-10",
                user_id=kamau.id,
            ),
            Expense(
                title="Kamau's Chicken Inn Combo",
                amount=890.00,
                category="Food",
                date="2026-12-13",
                user_id=kamau.id,
            ),
        ]

        db.session.add_all(wanjiku_expenses + kamau_expenses)
        db.session.commit()
        print("Seeded database: wanjiku (15 expenses) and kamau (2 expenses).")

if __name__ == "__main__":
    seed_database()
