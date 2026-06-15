# E-commerce Backend

A Django-based REST API for an e-commerce platform, built with [Django Ninja](https://django-ninja.dev/) and JWT authentication.

## Features

- JWT-based authentication (access + refresh tokens)
- User registration, login, profile management, password change
- Product catalog with categories, colors, and sizes
- Image uploads for products (front, back, side) and user profile pictures
- Shopping cart management
- Multiple shipping addresses per user
- Order placement with stock management (atomic transactions)
- Order lifecycle: place, cancel, return, replace
- Admin-only endpoints for managing categories, products, and order status
- Paginated listing endpoints with search filters

## Tech Stack

- **Framework:** Django 6.0
- **API:** Django Ninja
- **Auth:** PyJWT (HS256)
- **Database:** SQLite (default)

## Project Structure

```
ecommerce-backend/
├── config/          # Django project settings, URL routing, root API
├── accounts/        # User model, authentication, JWT, profile endpoints
├── ecommerce/       # Products, cart, addresses, orders
├── media/           # Uploaded images
├── manage.py
└── db.sqlite3
```

## Setup

1. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install django django-ninja pyjwt pillow
   ```

3. Apply migrations:
   ```bash
   python manage.py migrate
   ```

4. Create a superuser (for admin-only endpoints):
   ```bash
   python manage.py createsuperuser
   ```

5. Run the development server:
   ```bash
   python manage.py runserver
   ```

The API is served at `http://localhost:8000/api/` and the interactive docs at `http://localhost:8000/api/docs`.

## API Overview

### Accounts (`/api/accounts`)
- `POST /register` — register a new user (multipart, with optional profile picture)
- `POST /login` — get access and refresh tokens
- `POST /refresh` — exchange a refresh token for a new access token
- `POST /change-password` — change current user's password
- `GET /profile` — fetch the current user's profile
- `PUT /profile` — update the current user's profile

### Ecommerce (`/api/ecommerce`)

**Categories**
- `GET /categories` — list (paginated, supports `search`)
- `GET /categories/{id}` — get one
- `POST /categories` — admin only
- `PUT /categories/{id}` — admin only
- `DELETE /categories/{id}` — admin only

**Products**
- `GET /products` — list (paginated; supports `search`, `isfeatured`, `category_id`)
- `GET /products/{id}` — get one with colors and sizes
- `POST /products` — admin only (multipart, with up to 3 images)
- `PUT /products/{id}` — admin only
- `DELETE /products/{id}` — admin only
- `DELETE /colors/{id}` — admin only
- `DELETE /sizes/{id}` — admin only

**Cart**
- `GET /cart-items`
- `POST /add-cart-items`
- `PUT /update-cart-items/{id}`
- `DELETE /cart-items/{id}`
- `GET /cart-count`

**Addresses**
- `GET /address`
- `POST /add-address`
- `PUT /update-address/{id}`
- `DELETE /delete-address/{id}`

**Orders**
- `POST /place-order` — atomically decrements stock
- `POST /cancel-order/{id}` — restores stock
- `POST /return-order/{id}` — only for delivered orders, restores stock
- `POST /replace-order/{id}`
- `POST /modify-order-status/{id}` — admin only
- `GET /my-orders`

### Misc
- `GET /api/health` — health check

## Authentication

Protected endpoints expect a bearer token:

```
Authorization: Bearer <access_token>
```

Access tokens expire after 120 minutes; refresh tokens expire after 7 days.

## Notes

- `DEBUG=True` and the SQLite database are intended for local development only.
- Replace `SECRET_KEY` and switch to a production database before deploying.
- Uploaded media files are served from `/media/` while `DEBUG=True`.
