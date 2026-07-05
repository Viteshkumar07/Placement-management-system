# AI Powered Placement Management System

A full-stack placement management system built with Django, Django REST Framework, and Bootstrap 5. Features an advanced AI-powered resume analyzer that matches student skills against job requirements using Natural Language Processing.

## Features

* **Role-based Access:** Student, Company, and Admin dashboards.
* **AI Resume Parsing (Local NLP):** Extracts text from PDF resumes using `pdfplumber`, performs NLP processing using `spaCy` to extract skills, and calculates a semantic match score using TF-IDF and Cosine Similarity via `scikit-learn`.
* **JWT Authentication:** Secure API access via tokens.
* **Admin Analytics:** Visual representation of system stats via Chart.js and CSV exports.
* **API Documentation:** Interactive Swagger UI documentation for all endpoints via `drf-spectacular`.

## Screenshots
*(Add your actual screenshots to the `assets` folder and update paths below)*
- ![Dashboard](assets/dashboard.png)
- ![Job Board](assets/job_board.png)
- ![AI Analysis](assets/ai_analysis.png)

## Prerequisites
* Python 3.10+
* PostgreSQL (Optional for local dev, required for Production)

## Local Development Setup

1. **Clone the repository** (if applicable) and navigate to the directory:
   ```bash
   cd placepilot
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Download spaCy NLP Model:**
   ```bash
   python -m spacy download en_core_web_sm
   ```

5. **Environment Variables:**
   Create a `.env` file in the root directory:
   ```env
   SECRET_KEY=your_secret_key
   DEBUG=True
   # DATABASE_URL=postgres://user:password@localhost:5432/dbname (Optional, defaults to sqlite3)
   ```

6. **Run Migrations:**
   ```bash
   python manage.py migrate
   ```

7. **Seed Database with Sample Data:**
   You can populate the database with dummy users, jobs, and skills to test the system immediately:
   ```bash
   python manage.py seed_data
   ```
   *Note: This creates an admin user (admin/password123), a company user (techcorp/password123), and a student user (john_doe/password123).*

8. **Start the Development Server:**
   ```bash
   python manage.py runserver
   ```
   Visit `http://localhost:8000` to view the application frontend.

### Creating a Superuser
To access the standard Django Admin interface (`/admin/`), create a superuser:
```bash
python manage.py createsuperuser
```
Follow the prompts to enter a username, email, and password.

## API Documentation
The API documentation is automatically generated. While the server is running, visit:
* **Swagger UI:** `http://localhost:8000/api/docs/`
* **OpenAPI Schema:** `http://localhost:8000/api/schema/`

## Production Deployment (Render / Docker)

This project includes a `Dockerfile` and a `render.yaml` configuration for seamless deployment on Render.

1. Connect your repository to Render.
2. Create a "Blueprint" from the `render.yaml` file.
3. Render will automatically provision a PostgreSQL database, install the requirements (including the spaCy model via Dockerfile or post-build scripts if needed), and build the Docker container.
