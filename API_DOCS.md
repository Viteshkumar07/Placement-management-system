# PlacePilot API Documentation

PlacePilot provides a comprehensive RESTful API built with Django REST Framework. Authentication is handled via JSON Web Tokens (JWT).

## Base URL
`/api/`

## Authentication

### 1. Register User
`POST /accounts/register/`
* **Payload:** `{ "username": "...", "email": "...", "password": "...", "role": "student" | "company" }`
* **Response:** `{ "status": "User created successfully" }`

### 2. Login (Get Tokens)
`POST /accounts/login/`
* **Payload:** `{ "username": "...", "password": "..." }`
* **Response:** `{ "access": "eyJ...", "refresh": "eyJ..." }`
* **Note:** The access token contains `user_id`, `username`, and `role` claims.

## User Profiles

### 1. Get/Update Student Profile
`GET | PUT | PATCH /accounts/profile/student/`
* **Headers:** `Authorization: Bearer <access_token>`
* **Payload (Update):** Form-Data containing `resume_pdf`, `github_link`, etc.
* **Note:** Uploading a PDF resume will automatically trigger the AI parser to extract skills.

### 2. Get/Update Company Profile
`GET | PUT | PATCH /accounts/profile/company/`
* **Headers:** `Authorization: Bearer <access_token>`
* **Payload (Update):** `{ "company_name": "...", "description": "...", "industry": "..." }`

## Job Board

### 1. List Jobs
`GET /jobs/`
* **Headers:** `Authorization: Bearer <access_token>`
* **Query Parameters:** `?company__company_name=TechCorp`, `?location=NY`, `?search=Python`
* **Response:** List of job objects.

### 2. Create Job
`POST /jobs/`
* **Headers:** `Authorization: Bearer <access_token>` (Must be Company)
* **Payload:** `{ "title": "...", "description": "...", "requirements": "...", "salary": "...", "deadline": "YYYY-MM-DD", "required_skills": [1, 2, 3] }`

## Applications

### 1. Apply for a Job
`POST /applications/`
* **Headers:** `Authorization: Bearer <access_token>` (Must be Student)
* **Payload:** `{ "job_id": 1 }`
* **Note:** Calculates Match Percentage automatically based on stored extracted skills.

### 2. List Applications
`GET /applications/`
* **Headers:** `Authorization: Bearer <access_token>`
* **Response:** Returns applications made by the student OR applications received by the company.

### 3. Update Application Status
`POST /applications/<id>/change_status/`
* **Headers:** `Authorization: Bearer <access_token>` (Must be Company)
* **Payload:** `{ "status": "shortlisted" | "rejected" }`

## Notifications

### 1. List Notifications
`GET /notifications/`
* **Headers:** `Authorization: Bearer <access_token>`

### 2. Mark Notification as Read
`POST /notifications/<id>/mark_read/`
* **Headers:** `Authorization: Bearer <access_token>`
