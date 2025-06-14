# Applicant Management API Examples

This document provides examples of how to use the new applicant management endpoints.

## Endpoints Overview

### Applicant Endpoints
- `POST /applicants` - Create or update an applicant
- `GET /applicants` - Get all applicants
- `GET /applicants?skip=0&limit=20&search=<string>` - Get applicants with pagination and name search
- `GET /applicants/{applicant_id}` - Get specific applicant by ID
- `GET /applicants/email/{email}` - Get specific applicant by email
- `PUT /applicants/{applicant_id}` - Update applicant details
- `DELETE /applicants/{applicant_id}` - Delete an applicant

### Social Media Endpoints
- `POST /applicants/{applicant_id}/socials` - Add social media link
- `GET /applicants/{applicant_id}/socials` - Get applicant's social media links
- `DELETE /socials/{social_id}` - Delete a social media link

### Job Application Endpoints
- `POST /applications` - Create a job application
- `POST /applications/assign` - Assign applicant to job by email (merges on email)
- `POST /applications/bulk-assign` - Assign multiple applicants by email
- `GET /jobs/{job_id}/applications` - Get all applications for a job
- `GET /applicants/{applicant_id}/applications` - Get all applications for an applicant
- `PUT /applications/{application_id}/status` - Update application status
- `DELETE /applications/{application_id}` - Delete an application

### Job Endpoints
- `GET /jobs?include_chat_count=1` - List jobs with chat counts
- `GET /jobs/chat-counts?ids=<id1>,<id2>` - Get chat counts for jobs

## Example Usage

### 1. Create an Applicant with Social Media Links

```bash
curl -X POST "http://localhost:8000/applicants" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john.doe@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "phone_number": "+1-555-0123",
    "resume_markdown": "# John Doe\n\n## Contact Information\n**Email:** john.doe@example.com\n**Phone:** +1-555-0123\n**Location:** San Francisco, CA\n\n## Experience\n\n### Senior Software Engineer\n**Company:** Tech Corp\n**Duration:** 2020-2023\n**Description:** Led development of microservices architecture\n\n## Skills\n\n- Python\n- JavaScript\n- React\n- Node.js",
    "socials": [
      {
        "platform": "linkedin",
        "url": "https://linkedin.com/in/johndoe"
      },
      {
        "platform": "github",
        "url": "https://github.com/johndoe"
      },
      {
        "platform": "twitter",
        "url": "https://twitter.com/johndoe"
      },
      {
        "platform": "website",
        "url": "https://johndoe.dev"
      }
    ]
  }'
```

### 2. Get All Applicants

```bash
curl -X GET "http://localhost:8000/applicants"
```

### 3. Assign an Applicant to a Job by Email (Merge on Email)

```bash
curl -X POST "http://localhost:8000/applications/assign" \
  -H "Content-Type: application/json" \
  -d '{
    "job_id": "your-job-id-here",
    "email": "john.doe@example.com",
    "status": "applied",
    "notes": "Strong candidate with excellent experience"
  }'
```

### 4. Bulk Assign Applicants to a Job

```bash
curl -X POST "http://localhost:8000/applications/bulk-assign" \
  -H "Content-Type: application/json" \
  -d '{
    "job_id": "your-job-id-here",
    "emails": ["first@example.com", "second@example.com"],
    "status": "applied"
  }'
```

### 5. Get All Applications for a Job

```bash
curl -X GET "http://localhost:8000/jobs/{job_id}/applications"
```

### 5. Update Application Status

```bash
curl -X PUT "http://localhost:8000/applications/{application_id}/status" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "interviewed",
    "notes": "Great interview, moving to final round"
  }'
```

### 7. Add Additional Social Media Link

```bash
curl -X POST "http://localhost:8000/applicants/{applicant_id}/socials" \
  -H "Content-Type: application/json" \
  -d '{
    "platform": "instagram",
    "url": "https://instagram.com/johndoe"
  }'
```

## Database Relationships

### One-to-Many: Applicant → Socials
Each applicant can have multiple social media links. When an applicant is deleted, all their social media links are automatically deleted.

### Many-to-Many: Jobs ↔ Applicants (through JobApplication)
- Each job can have multiple applicants
- Each applicant can apply to multiple jobs
- The relationship is managed through the `job_applications` table
- Additional data like status and notes are stored in the junction table

### Email-Based Merging
When creating an applicant or assigning them to a job, the system uses email as the unique identifier. If an applicant with the same email already exists, their data will be updated rather than creating a duplicate.

## Supported Social Media Platforms

The system supports the following social media platforms:
- `linkedin` - LinkedIn profile
- `github` - GitHub profile
- `twitter` - Twitter/X profile
- `instagram` - Instagram profile
- `website` - Personal website

## Application Statuses

The system supports the following application statuses:
- `applied` - Initial application submitted
- `reviewing` - Application under review
- `interviewed` - Applicant has been interviewed
- `rejected` - Application rejected
- `hired` - Applicant hired 