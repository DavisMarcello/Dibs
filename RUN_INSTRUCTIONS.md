# How to Run Dibs Server

## Prerequisites
- Python 3.8 or higher
- Virtual environment (venv) already created

## Step-by-Step Instructions

### 1. Navigate to the project directory
```bash
cd "/Users/davis/PROJECT 🔥🔥🔥/Dibs"
```

### 2. Activate the virtual environment
```bash
source venv/bin/activate
```

**Note:** On Windows, use:
```bash
venv\Scripts\activate
```

### 3. Install dependencies (if not already installed)
```bash
pip install -r requirements.txt
```

### 4. Run database migrations (if needed)
```bash
python manage.py migrate
```

### 5. Run the development server on port 8001
```bash
python manage.py runserver 8001
```

### 6. Access the application
Open your browser and go to:
- **Landing Page**: http://localhost:8001/
- **Admin Panel**: http://localhost:8001/admin/

## Quick Start (One-liner)
```bash
cd "/Users/davis/PROJECT 🔥🔥🔥/Dibs" && source venv/bin/activate && python manage.py runserver 8001
```

## Deactivate Virtual Environment
When you're done, deactivate the virtual environment:
```bash
deactivate
```

## Troubleshooting

### If you get "ModuleNotFoundError"
Make sure the virtual environment is activated and dependencies are installed:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### If port 8001 is already in use
Use a different port:
```bash
python manage.py runserver 8002
```

### If you need to create a superuser
```bash
python manage.py createsuperuser
```

