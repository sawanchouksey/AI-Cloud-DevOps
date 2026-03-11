# AI Digital Twin — AWS Bedrock Deployment

> Part of the [AI-Cloud-DevOps](https://github.com/sawanchouksey/AI-Cloud-DevOps) repository

A conversational AI Digital Twin deployed on AWS using Lambda, API Gateway, S3, CloudFront, and Bedrock. Infrastructure managed with Terraform.

## Architecture

```
User Browser
    ↓ HTTPS
CloudFront (CDN)
    ↓
S3 Static Website (Next.js Frontend)
    ↓ HTTPS API Calls
API Gateway (HTTP API)
    ↓
Lambda Function (FastAPI Backend)
    ├── AWS Bedrock (AI Responses)
    └── S3 Memory Bucket (Conversation Persistence)
```

## Project Structure

```
twin/
├── backend/                    # FastAPI + AWS Bedrock
│   ├── server.py              # Main API server
│   ├── lambda_handler.py      # Lambda entry point (Mangum)
│   ├── context.py             # System prompt builder
│   ├── resources.py           # Personal data loader
│   ├── deploy.py              # Lambda packaging script
│   ├── requirements.txt       # Python dependencies
│   └── data/                  # Personal data files
│       ├── facts.json         # Structured profile data
│       ├── summary.txt        # Bio / summary
│       └── style.txt          # Communication style
│
├── frontend/                   # Next.js 15 + React 19
│   ├── app/
│   │   ├── layout.tsx         # Root layout
│   │   ├── page.tsx           # Home page
│   │   └── globals.css        # Tailwind CSS v4
│   ├── components/
│   │   └── twin.tsx           # Chat interface component
│   ├── package.json
│   ├── next.config.ts         # Static export for S3
│   └── tsconfig.json
│
├── terraform/                  # Infrastructure as Code
│   ├── versions.tf            # Provider & Terraform config
│   ├── variables.tf           # Input variables
│   ├── main.tf                # S3, IAM, Lambda, API GW, CloudFront
│   ├── dns.tf                 # Optional: Route53 + ACM
│   ├── outputs.tf             # Deployment URLs & resource names
│   ├── terraform.tfvars       # Default values (dev)
│   └── backend-setup.tf       # One-time S3 state backend setup
│
├── scripts/                    # Deploy & destroy automation
│   ├── deploy.sh / deploy.ps1
│   └── destroy.sh / destroy.ps1
│
├── .github/workflows/
│   └── deploy.yml             # CI/CD with GitHub Actions + OIDC
│
├── .env.example               # Required environment variables
├── .gitignore
└── memory/                    # Local conversation storage (dev)
```

## Quick Start

### Prerequisites

- Python 3.12 + [uv](https://docs.astral.sh/uv/)
- Node.js 20+
- Docker Desktop (for Lambda packaging)
- AWS CLI configured (`aws configure`)
- Terraform 1.x+

### 1. Backend (local dev)

```bash
cd backend
cp ../.env.example .env     # Edit with your settings
uv init --bare
uv python pin 3.12
uv add -r requirements.txt
uv run uvicorn server:app --reload
```

### 2. Frontend (local dev)

```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:3000`

### 3. Deploy to AWS

```powershell
# Windows
.\scripts\deploy.ps1 -Environment dev

# Mac/Linux
./scripts/deploy.sh dev
```

### 4. Destroy

```powershell
# Windows
.\scripts\destroy.ps1 -Environment dev

# Mac/Linux
./scripts/destroy.sh dev
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DEFAULT_AWS_REGION` | AWS region | `us-east-1` |
| `BEDROCK_MODEL_ID` | Bedrock model | `global.amazon.nova-2-lite-v1:0` |
| `CORS_ORIGINS` | Allowed origins | `http://localhost:3000` |
| `USE_S3` | Use S3 for memory | `false` |
| `S3_BUCKET` | Memory bucket name | — |
| `NEXT_PUBLIC_API_URL` | API URL for frontend | `http://localhost:8000` |

## Terraform Environments

```bash
# Deploy dev
./scripts/deploy.sh dev

# Deploy test
./scripts/deploy.sh test

# Deploy prod (using prod.tfvars)
./scripts/deploy.sh prod
```

Each environment gets isolated resources: separate Lambda, S3 buckets, API Gateway, and CloudFront distribution.
