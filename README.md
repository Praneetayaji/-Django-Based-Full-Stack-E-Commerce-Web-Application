A fully functional E-Commerce platform built using Django (Python), SQLite, Razorpay API, HTML, CSS, and Bootstrap. This project provides an end-to-end shopping experience including product listing, category-wise browsing, shopping cart, wishlist, secure checkout, and order management.
Features:
User Authentication & Role-Based Access
Product Management
Shopping Cart & Wishlist
Order Management & Payments
Admin Dashboard
Responsive UI

Tech Stack:
Frontend: HTML, CSS, Bootstrap
Backend: Django (Python)
Database: SQLite
Payment Gateway: Razorpay API
Authentication: Django Auth System (with role-based access control)

Installation & Setup:

1.Clone the repository
git clone https://github.com/your-username/Django-Ecommerce.git
cd Django-Ecommerce

2.Create and activate virtual environment
python -m venv venv
venv\Scripts\activate      

3.Install dependencies
pip install -r requirements.txt

4.Run migrations
python manage.py migrate

5.Create superuser
python manage.py createsuperuser

6.Add Razorpay API keys
Open settings.py or .env file
Add your Razorpay KEY_ID and KEY_SECRET

7.Run development server
python manage.py runserver

Now visit http://127.0.0.1:8000/

Future Enhancements:
Product reviews and ratings
Wishlist sharing
Email/SMS notifications on orders
AI-powered product recommendations
Docker deployment

