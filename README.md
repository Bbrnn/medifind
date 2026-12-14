# MediFind

**Discover healthcare facilities. Compare your options. Make informed decisions.**

MediFind is a location-based hospital discovery and recommendation platform designed to help people find suitable healthcare facilities based on their location, medical needs, preferences and available facility information.

The platform aims to make healthcare discovery easier by bringing essential hospital information into one place, helping users make more informed decisions about where to seek care.

MediFind is initially focused on Nairobi County, Kenya, with a long-term goal of supporting healthcare facility discovery across the country.

## The Problem

Finding an appropriate hospital can be challenging, particularly when someone needs a specific medical service or is unfamiliar with the healthcare facilities in their area.

People may struggle to establish:
- Which hospitals are nearby.
- Which facilities offer the medical services they need.
- Whether a facility is public, private or faith-based.
- Which insurance providers a facility lists as accepted.
- Whether a facility has recent operational updates that may influence their choice.

MediFind aims to address these challenges through location-aware discovery, facility information and personalised recommendations.

## Key Features

### 1. Location-Based Hospital Discovery
- Discover healthcare facilities near your current location.
- Search using a manually selected location.
- View facilities through map and list interfaces.
- Filter facilities by distance and other relevant attributes.

### 2. Personalised Hospital Recommendations
- Match facilities against preferred medical services.
- Consider public, private and other ownership categories.
- Account for insurance preferences.
- Consider distance and available operational information.
- Provide understandable reasons behind recommendations.

### 3. Healthcare Facility Information
- Facility name, location and contact information.
- Facility ownership and level.
- Available medical services.
- Listed insurance providers.
- Verification status and relevant operational updates.

### 4. Operational Information
- Allow authorised hospital representatives to update facility information.
- Support updates for individual medical services.
- Record update timestamps and sources.
- Distinguish recent information from outdated or unavailable information.

### 5. Role-Based Access

MediFind supports three primary user roles:

| Role | Responsibilities |
|---|---|
| Patient | Discover hospitals, manage preferences and receive recommendations. |
| Hospital Representative | Manage information for assigned healthcare facilities after approval. |
| Administrator | Manage users, facilities, representative applications, services and platform information. |

Basic hospital discovery is available without registration. Authentication is required for personalised features and protected account operations.

## Technology Stack

### Backend
- Python
- Django
- Django REST Framework
- Django REST Framework Simple JWT
- drf-spectacular (OpenAPI documentation)

### Database and Geospatial
- PostgreSQL
- PostGIS
- GeoDjango

### Frontend
- Next.js
- React
- Tailwind CSS

### Development and API Testing
- Git and GitHub
- Postman
- Swagger UI / OpenAPI

## Database Requirements

MediFind uses PostgreSQL with PostGIS to support geospatial queries and location-based healthcare facility discovery.

Required software:

- PostgreSQL 18+
- PostGIS 3.6+

Enable PostGIS in the MediFind database:

```sql
CREATE EXTENSION IF NOT EXISTS postgis;
```

Verify the installation:

```sql
SELECT PostGIS_Version();
```

## Project Structure

```text
medifind/
│
├── backend/
│   ├── apps/
│   │   ├── accounts/
│   │   ├── facilities/
│   │   ├── services/
│   │   ├── operations/
│   │   ├── insurance/
│   │   ├── integrations/
│   │   ├── recommendations/
│   │   └── core/
│   │
│   ├── config/
│   ├── manage.py
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│
└── README.md
```

## Getting Started

### Prerequisites

Ensure you have installed:

- Python 3.12+
- Node.js 22+
- PostgreSQL 18+
- PostGIS 3.6+
- Git

### 1. Clone the Repository

```bash
git clone git@github.com:Bbrnn/medifind.git
cd medifind
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Environment Configuration

Create your local environment file:

```bash
cp .env.example .env
```

Update `.env` with your local database credentials, Django secret key and other required environment variables.

Never commit your actual `.env` file or credentials to GitHub.

### 4. Database Setup

Create a PostgreSQL database and database user, then enable PostGIS:

```sql
CREATE EXTENSION IF NOT EXISTS postgis;
```

Configure the database connection in your `.env` file.

### 5. Apply Migrations

```bash
python manage.py migrate
```

### 6. Create an Administrator

```bash
python manage.py createsuperuser
```

### 7. Start the Backend Server

```bash
python manage.py runserver
```

The backend will be available at:

`http://127.0.0.1:8000/`

### 8. API Documentation

Once the backend is running, access:

- Swagger UI: `http://127.0.0.1:8000/api/docs/`
- ReDoc: `http://127.0.0.1:8000/api/redoc/`
- OpenAPI schema: `http://127.0.0.1:8000/api/schema/`

## Security

Security is an important consideration in MediFind's development.

Current and planned measures include:

- JWT-based authentication.
- Short-lived access tokens and rotating refresh tokens.
- Refresh-token blacklisting during logout.
- Role-based access control.
- Password validation and secure password-reset workflows.
- Approval and facility-assignment requirements for hospital representatives.
- Environment-based configuration for sensitive credentials.

## Development Roadmap

MediFind is being developed incrementally.

- [x] Project structure and backend environment setup.
- [x] PostgreSQL and PostGIS integration.
- [x] Custom user model and patient profiles.
- [x] JWT authentication and token refresh.
- [x] Logout and password-reset API foundations.
- [x] API documentation setup.
- [ ] Healthcare facility management.
- [ ] Hospital representative approval and assignment workflows.
- [ ] Medical service management.
- [ ] Insurance provider management.
- [ ] Facility operational updates.
- [ ] Location-based facility discovery.
- [ ] Personalised recommendation engine.
- [ ] Frontend implementation and API integration.
- [ ] Testing and deployment.

## Project Vision

MediFind aims to make healthcare facility discovery more accessible, transparent and informed.

By combining geospatial search, structured facility information and personalised recommendations, the platform seeks to help people identify healthcare facilities that better match their needs.

**MediFind — Find the care that fits.**