# Workzo - Service Booking Platform ⚡

Workzo is a Django-based full-stack web application where users can book skilled workers (like plumbers, electricians, cleaners, etc.), similar to Swiggy but for services.

## Prerequisites
- Python 3.x installed on your system
- Git (optional, for version control)

## Setup Instructions

### 1. Set Up the Virtual Environment
To keep dependencies isolated, it's highly recommended to use a virtual environment.

**Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```cmd
python -m venv venv
venv\Scripts\activate
```

### 2. Install Dependencies
With your virtual environment activated, install the required Python packages:
```bash
pip install -r requirements.txt
```

### 3. Database Setup (SQLite)
Since we are using SQLite (the default), no external database setup is needed. The database will be created automatically when you run migrations.

```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Seed the Database with Sample Data
We created a custom command to populate the database with categories, workers, services, and a superuser (admin).

```bash
python manage.py seed_data
```

This will create:
- **Admin**: `admin` / `admin123`
- **Workers**: `ramesh_plumber` / `worker123`, `priya_electrician` / `worker123`, `suresh_cleaner` / `worker123`
- **Customers**: `customer1` / `customer123`, `customer2` / `customer123`

### 5. Run the Server
Start the local Django development server:
```bash
python manage.py runserver
```

Now, open your browser and go to:
- **Homepage:** `http://127.0.0.1:8000/`
- **Admin Panel:** `http://127.0.0.1:8000/admin/`

## Stopping the Server
Press `Ctrl + C` in the terminal to stop the server.
To exit the virtual environment, simply run:
```bash
deactivate
```
