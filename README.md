# Flask Expenses REST API

A secure, JWT-authenticated RESTful API for tracking personal expenses. Built with **Flask**, **Flask-RESTful**, **Flask-SQLAlchemy**, **Flask-Migrate**, and **Flask-Bcrypt**, featuring full CRUD operations, database pagination, and strict per-user data isolation.

## Project Structure

```text
flask_expenses_api/
├── .env                 # Environment secrets & database URI (ignored by Git)
├── .gitignore           # Git ignore rules
├── LICENSE              # MIT License
├── Pipfile              # Pipenv dependencies
├── README.md            # Project setup & API documentation
├── app.py               # Flask application factory, CORS, and JWT config
├── models.py            # SQLAlchemy User and Expense models
├── resources.py         # RESTful auth and owner-protected CRUD endpoints
├── seed.py              # Database seeding script using Faker
└── migrations/          # Flask-Migrate / Alembic schema migrations
```

## How to Run the Application

1. **Install Dependencies & Activate Environment**
   ```bash
   pipenv install --skip-lock
   pipenv shell
   ```

2. **Configure Environment Variables**
   Create a `.env` file in the root directory:
   ```env
   SECRET_KEY=dev-secret-key-change-in-production
   JWT_SECRET_KEY=jwt-secret-key-change-in-production
   DATABASE_URL=sqlite:///expenses.db
   ```

3. **Apply Database Migrations**
   ```bash
   flask --app app db upgrade
   ```

4. **Seed the Database**
   ```bash
   python seed.py
   ```
   - **Test User 1:** `wanjiku` / `pass1234` (15 seeded expenses for testing pagination)
   - **Test User 2:** `kamau` / `pass1234` (2 seeded expenses for testing cross-user access control)

5. **Start the Server**
   ```bash
   python app.py
   ```
   The API runs at `http://127.0.0.1:5000`.

## API Endpoints

### Authentication

| Method | Endpoint | Auth Required | Request Body | Description |
| :--- | :--- | :--- | :--- | :--- |
| `POST` | `/register` | No | `{"username", "password"}` | Register a new user and receive a JWT |
| `POST` | `/login` | No | `{"username", "password"}` | Authenticate credentials and receive a JWT |
| `GET` | `/me` | Bearer Token | — | Retrieve the authenticated user's profile |

### Expenses (Owner-Protected)
*All `/expenses` routes require `Authorization: Bearer <access_token>`.*

| Method | Endpoint | Query / Body | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/expenses` | `?page=1&per_page=10` | Paginated list of the logged-in user's expenses |
| `POST` | `/expenses` | `{"title", "amount", "category"?, "date"?}` | Create a new expense owned by the user |
| `PATCH` | `/expenses/<id>` | `{"title"?, "amount"?, "category"?, "date"?}` | Update an expense owned by the user |
| `DELETE` | `/expenses/<id>` | — | Delete an expense owned by the user |

## License
This project is licensed under the [MIT License](LICENSE).
