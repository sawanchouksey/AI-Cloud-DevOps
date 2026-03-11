# AI-Cloud-DevOps — Complete Course Guide

> **A consolidated, hands-on reference covering everything from deploying your first API to building cloud-native AI agents on AWS.** This guide distills 12 modules of practical training into a single, searchable document with all commands, code snippets, architecture patterns, and explanations.
>
> 📂 **Repository:** [AI-Cloud-DevOps](https://github.com/sawanchouksey/AI-Cloud-DevOps)

---

## 📑 Table of Contents

| # | Module | Technologies |
|---|--------|-------------|
| 1 | [FastAPI + Vercel Deployment](#module-1-fastapi--vercel-deployment) | Python, FastAPI, Vercel CLI |
| 2 | [Full-Stack Next.js + FastAPI SaaS](#module-2-full-stack-nextjs--fastapi-saas) | Next.js, React, TypeScript, SSE Streaming |
| 3 | [Authentication & Subscriptions](#module-3-authentication--subscriptions) | Clerk, JWT, JWKS, Billing |
| 4 | [Healthcare AI Application](#module-4-healthcare-ai-application) | Pydantic, Structured Prompts, Forms |
| 5 | [Docker & AWS App Runner](#module-5-docker--aws-app-runner) | Docker, ECR, App Runner, IAM |
| 6 | [AI Digital Twin (Local)](#module-6-ai-digital-twin) | Next.js App Router, FastAPI, OpenAI, Memory |
| 7 | [AWS Lambda + S3 + CloudFront](#module-7-aws-lambda--s3--cloudfront) | Lambda, API Gateway, S3, CloudFront |
| 8 | [AWS Bedrock Integration](#module-8-aws-bedrock-integration) | Bedrock, Nova Models, CloudWatch |
| 9 | [Infrastructure as Code (Terraform)](#module-9-terraform-infrastructure-as-code) | Terraform, HCL, Workspaces, State |
| 10 | [CI/CD with GitHub Actions](#module-10-cicd-with-github-actions) | GitHub Actions, OIDC, Remote State |
| 11 | [Advanced AI Agents](#module-11-advanced-ai-agents) | Cybersecurity Agent, Multi-Agent Systems |
| 12 | [AWS Bedrock AgentCore](#module-12-aws-bedrock-agentcore) | AgentCore, Strands SDK, Code Interpreter |
| — | [Foundation Guides](#foundation-guides) | Python, Git, CLI, Jupyter, APIs |

---

## Module 1: FastAPI + Vercel Deployment

### 🎯 Goal
Deploy a Python API to production on Vercel in under 10 minutes.

### Prerequisites
- A Vercel account ([vercel.com](https://vercel.com))
- An IDE (Cursor, VS Code, etc.)
- Node.js installed ([nodejs.org](https://nodejs.org))

### Step 1 — Create Your FastAPI App

Create a folder called `instant/`, then create these 3 files:

**`instant.py`**
```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def instant():
    return "Live from production!"
```

**`requirements.txt`**
```
fastapi
uvicorn
```

**`vercel.json`**
```json
{
    "builds": [
        { "src": "instant.py", "use": "@vercel/python" }
    ],
    "routes": [
        { "src": "/(.*)", "dest": "instant.py" }
    ]
}
```

### Step 2 — Deploy to Vercel

```bash
# Install Vercel CLI
npm install -g vercel

# Login to Vercel
vercel login

# Deploy (dev)
vercel .

# Deploy to production
vercel --prod
```

### Step 3 — Add OpenAI Integration

Update `requirements.txt`:
```
fastapi
uvicorn
openai
```

Update `instant.py`:
```python
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from openai import OpenAI

app = FastAPI()

@app.get("/", response_class=HTMLResponse)
def instant():
    client = OpenAI()
    message = "You are on a website just deployed! Reply with an enthusiastic welcome!"
    messages = [{"role": "user", "content": message}]
    response = client.chat.completions.create(model="gpt-5-nano", messages=messages)
    reply = response.choices[0].message.content.replace("\n", "<br/>")
    return f"<html><body><p>{reply}</p></body></html>"
```

Add your API key as an environment variable:
```bash
vercel env add OPENAI_API_KEY
# Paste your key, select all environments
```

### 💡 Key Concepts Learned
- **FastAPI**: Python web framework for building APIs
- **Vercel**: Serverless deployment platform
- **Environment Variables**: Secure way to store secrets (`vercel env add`)
- **`vercel.json`**: Tells Vercel how to build and route your Python app

---

## Module 2: Full-Stack Next.js + FastAPI SaaS

### 🎯 Goal
Build a Business Idea Generator with React frontend, Python backend, real-time streaming.

### Step 1 — Create Next.js Project

```bash
npx create-next-app saas --typescript
# Choose: ESLint, Tailwind CSS, NO src dir, NO App Router, NO Turbopack
```

**Project Structure (Pages Router):**
```
saas/
├── pages/           # Each file = a route
│   ├── _app.tsx     # App wrapper (providers, global styles)
│   ├── _document.tsx # HTML document structure
│   └── index.tsx    # Homepage → "/"
├── styles/
│   └── globals.css  # Tailwind CSS imports
├── api/             # Python backend (FastAPI)
│   └── index.py     # API server
├── package.json
└── requirements.txt
```

### Step 2 — Backend API with Streaming

**`api/index.py`**
```python
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from openai import OpenAI

app = FastAPI()

@app.get("/api")
def idea():
    client = OpenAI()
    prompt = [{"role": "user", "content": "Come up with a new business idea for AI Agents"}]
    stream = client.chat.completions.create(model="gpt-5-nano", messages=prompt, stream=True)

    def event_stream():
        for chunk in stream:
            text = chunk.choices[0].delta.content
            if text:
                lines = text.split("\n")
                for line in lines:
                    yield f"data: {line}\n"
                yield "\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")
```

### Step 3 — Frontend with SSE Streaming + Markdown

```bash
npm install react-markdown remark-gfm remark-breaks @tailwindcss/typography
```

**`pages/index.tsx`**
```typescript
"use client"
import { useEffect, useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import remarkBreaks from 'remark-breaks';

export default function Home() {
    const [idea, setIdea] = useState<string>('…loading');

    useEffect(() => {
        const evt = new EventSource('/api');
        let buffer = '';
        evt.onmessage = (e) => { buffer += e.data; setIdea(buffer); };
        evt.onerror = () => { evt.close(); };
        return () => { evt.close(); };
    }, []);

    return (
        <main className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
            <div className="container mx-auto px-4 py-12">
                <h1 className="text-5xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent mb-4">
                    Business Idea Generator
                </h1>
                <div className="bg-white rounded-2xl shadow-xl p-8 bg-opacity-95">
                    <div className="markdown-content">
                        <ReactMarkdown remarkPlugins={[remarkGfm, remarkBreaks]}>
                            {idea}
                        </ReactMarkdown>
                    </div>
                </div>
            </div>
        </main>
    );
}
```

### 💡 Key Concepts Learned
- **Pages Router**: `pages/index.tsx` → `/`, `pages/product.tsx` → `/product`
- **`"use client"`**: Marks components that run in the browser
- **Server-Sent Events (SSE)**: Real-time streaming from server to client via `EventSource`
- **Tailwind CSS**: Utility-first CSS (`bg-blue-500`, `p-4`, `rounded-lg`)
- **ReactMarkdown**: Renders Markdown content beautifully in React

---

## Module 3: Authentication & Subscriptions

### 🎯 Goal
Add enterprise-grade auth with Clerk + subscription billing.

### Part 1: Authentication

```bash
npm install @clerk/nextjs@6.39.0
npm install @microsoft/fetch-event-source
```

**`.env.local`** (create in project root):
```bash
NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_test_...
CLERK_SECRET_KEY=sk_test_...
CLERK_JWKS_URL=https://...
```

**`pages/_app.tsx`** — Wrap with ClerkProvider:
```typescript
import { ClerkProvider } from '@clerk/nextjs';
import type { AppProps } from 'next/app';
import '../styles/globals.css';

export default function MyApp({ Component, pageProps }: AppProps) {
  return (
    <ClerkProvider {...pageProps}>
      <Component {...pageProps} />
    </ClerkProvider>
  );
}
```

**Backend with JWT verification** — `api/index.py`:
```python
import os
from fastapi import FastAPI, Depends
from fastapi.responses import StreamingResponse
from fastapi_clerk_auth import ClerkConfig, ClerkHTTPBearer, HTTPAuthorizationCredentials
from openai import OpenAI

app = FastAPI()
clerk_config = ClerkConfig(jwks_url=os.getenv("CLERK_JWKS_URL"))
clerk_guard = ClerkHTTPBearer(clerk_config)

@app.get("/api")
def idea(creds: HTTPAuthorizationCredentials = Depends(clerk_guard)):
    user_id = creds.decoded["sub"]  # Authenticated user ID
    client = OpenAI()
    # ... generate and stream response
```

**Requirements:**
```
fastapi
uvicorn
openai
fastapi-clerk-auth
```

### Part 2: Subscriptions

In Clerk Dashboard → Configure → Subscription Plans:
- Create "Premium Subscription" with key `premium_subscription`

**Protect routes with subscription:**
```typescript
import { Protect, PricingTable, UserButton } from '@clerk/nextjs';

export default function Product() {
    return (
        <Protect
            plan="premium_subscription"
            fallback={<PricingTable />}   // Shows pricing if no subscription
        >
            <IdeaGenerator />             // Shows app if subscribed
        </Protect>
    );
}
```

### 💡 Key Concepts Learned
- **JWT (JSON Web Token)**: Digitally signed token proving user identity
- **JWKS**: Public keys endpoint for verifying JWTs without contacting Clerk
- **Auth Flow**: User signs in → Gets JWT → Sends JWT to backend → Backend verifies with JWKS
- **`<Protect plan="...">`**: Conditional rendering based on subscription status

---

## Module 4: Healthcare AI Application

### 🎯 Goal
Transform the SaaS into a healthcare consultation assistant with structured forms and AI summaries.

```bash
npm install react-datepicker
npm install --save-dev @types/react-datepicker
```

### Backend — Structured Prompts

```python
from pydantic import BaseModel

class Visit(BaseModel):
    patient_name: str
    date_of_visit: str
    notes: str

system_prompt = """
You are provided with notes from a patient's visit. Reply with:
### Summary of visit for the doctor's records
### Next steps for the doctor
### Draft of email to patient in patient-friendly language
"""

@app.post("/api")
def consultation_summary(visit: Visit, creds = Depends(clerk_guard)):
    prompt = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Patient: {visit.patient_name}\nDate: {visit.date_of_visit}\nNotes:\n{visit.notes}"}
    ]
    stream = client.chat.completions.create(model="gpt-5-nano", messages=prompt, stream=True)
    # ... stream response
```

### 💡 Key Concepts Learned
- **Pydantic Models**: Data validation on the backend
- **System Prompts**: Control AI output format/structure
- **POST requests**: Sending form data instead of GET parameters
- **Domain-specific AI**: Tailoring AI for specific industries

---

## Module 5: Docker & AWS App Runner

### 🎯 Goal
Containerize the app with Docker and deploy to AWS App Runner.

### Docker Setup

**Install Docker Desktop** from [docker.com](https://docker.com/products/docker-desktop)

```bash
# Verify
docker --version
docker run hello-world
```

### Dockerfile (Multi-stage Build)

```dockerfile
# Stage 1: Build Next.js static files
FROM node:22-alpine AS frontend-builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
ARG NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY
ENV NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=$NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY
RUN npm run build

# Stage 2: Python runtime
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY api/server.py .
COPY --from=frontend-builder /app/out ./static
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"
EXPOSE 8000
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Build & Run Locally

```bash
# Mac/Linux
docker build \
  --build-arg NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY="$NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY" \
  -t consultation-app .

docker run -p 8000:8000 \
  -e CLERK_SECRET_KEY="$CLERK_SECRET_KEY" \
  -e OPENAI_API_KEY="$OPENAI_API_KEY" \
  consultation-app
```

```powershell
# Windows
docker build `
  --build-arg NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY="$env:NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY" `
  -t consultation-app .

docker run -p 8000:8000 `
  -e CLERK_SECRET_KEY="$env:CLERK_SECRET_KEY" `
  -e OPENAI_API_KEY="$env:OPENAI_API_KEY" `
  consultation-app
```

### AWS Setup

#### 1. Create AWS Account
- Visit [aws.amazon.com](https://aws.amazon.com) → Create Account
- **Don't choose free tier** (doesn't include App Runner)
- Enable MFA on root account

#### 2. Set Up Budget Alerts
- Billing → Budgets → Create: $1, $5, $10 monthly budgets

#### 3. Create IAM User
- Username: `aiengineer`
- Group: `BroadAIEngineerAccess`
- Policies: `AWSAppRunnerFullAccess`, `AmazonEC2ContainerRegistryFullAccess`, `CloudWatchLogsFullAccess`, `IAMFullAccess`

#### 4. Configure AWS CLI
```bash
aws configure
# Enter: Access Key, Secret Key, Region (us-east-1), Output (json)
```

#### 5. Push to ECR & Deploy

```bash
# Authenticate Docker to ECR
aws ecr get-login-password --region $DEFAULT_AWS_REGION | \
  docker login --username AWS --password-stdin $AWS_ACCOUNT_ID.dkr.ecr.$DEFAULT_AWS_REGION.amazonaws.com

# Build for AWS (CRITICAL for Apple Silicon Macs!)
docker build --platform linux/amd64 \
  --build-arg NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY="$NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY" \
  -t consultation-app .

# Tag & push
docker tag consultation-app:latest $AWS_ACCOUNT_ID.dkr.ecr.$DEFAULT_AWS_REGION.amazonaws.com/consultation-app:latest
docker push $AWS_ACCOUNT_ID.dkr.ecr.$DEFAULT_AWS_REGION.amazonaws.com/consultation-app:latest
```

Then create an App Runner service in the AWS Console pointing to the ECR image.

### 💡 Key Concepts Learned
- **Docker**: Package apps in portable containers
- **Multi-stage builds**: Separate build and runtime for smaller images
- **ECR**: AWS container registry (like Docker Hub, but in your AWS account)
- **App Runner**: Managed container hosting (like "Vercel for Docker")
- **IAM**: Identity & Access Management — always use limited users, never root
- **`--platform linux/amd64`**: Required for Apple Silicon Macs deploying to AWS

---

## Module 6: AI Digital Twin

### 🎯 Goal
Build a conversational AI representing a person, with a chat UI and conversation memory.

### App Router vs Pages Router

| Feature | Pages Router (Week 1) | App Router (Week 2) |
|---------|----------------------|---------------------|
| Routes | `pages/index.tsx` → `/` | `app/page.tsx` → `/` |
| Nesting | `pages/about.tsx` | `app/about/page.tsx` |
| Default | Client-side | Server Components |
| Recommended | Legacy projects | New projects |

### Project Setup

```bash
# Create Next.js with App Router
npx create-next-app@latest frontend --typescript --tailwind --app --no-src-dir

# Install Python package manager (uv)
# Mac/Linux:
curl -LsSf https://astral.sh/uv/install.sh | sh
# Windows:
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Backend with Memory

**`backend/server.py`** — Core concepts:
```python
from fastapi import FastAPI
from dotenv import load_dotenv
import json, os, uuid
from datetime import datetime
from openai import OpenAI
from context import prompt

load_dotenv()
app = FastAPI()

MEMORY_DIR = os.getenv("MEMORY_DIR", "../memory")

def load_conversation(session_id: str):
    file_path = os.path.join(MEMORY_DIR, f"{session_id}.json")
    if os.path.exists(file_path):
        with open(file_path, "r") as f:
            return json.load(f)
    return []

def save_conversation(session_id: str, messages):
    os.makedirs(MEMORY_DIR, exist_ok=True)
    with open(os.path.join(MEMORY_DIR, f"{session_id}.json"), "w") as f:
        json.dump(messages, f, indent=2)

@app.post("/chat")
async def chat(request: ChatRequest):
    session_id = request.session_id or str(uuid.uuid4())
    conversation = load_conversation(session_id)
    response = call_openai(conversation, request.message)
    # Save both user message and assistant response
    save_conversation(session_id, conversation)
    return {"response": response, "session_id": session_id}
```

### Frontend Chat Component

**`frontend/components/twin.tsx`** — Key pattern:
```typescript
"use client";
import { useState, useRef, useEffect } from "react";

export default function Twin() {
  const [messages, setMessages] = useState([]);
  const [sessionId, setSessionId] = useState("");

  const sendMessage = async () => {
    const response = await fetch(
      `${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/chat`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: input, session_id: sessionId || undefined }),
      }
    );
    const data = await response.json();
    if (!sessionId) setSessionId(data.session_id);
    // Update messages...
  };
}
```

### 💡 Key Concepts Learned
- **Conversation Memory**: File-based persistence for chat history
- **Session IDs**: UUID-based session tracking across requests
- **System Prompts**: Personality injection via context files
- **`uv`**: Modern Python package manager (10-100× faster than pip)

---

## Module 7: AWS Lambda + S3 + CloudFront

### 🎯 Goal
Deploy the Digital Twin to AWS serverless architecture.

### Architecture
```
User Browser → CloudFront (CDN/HTTPS) → S3 Frontend (Static Site)
                                     → API Gateway → Lambda (FastAPI Backend) → S3 Memory
```

### Lambda Handler

**`backend/lambda_handler.py`**
```python
from mangum import Mangum
from server import app

handler = Mangum(app)
```

### Lambda Packaging Script

**`backend/deploy.py`** — Builds a deployment zip using Docker:
```python
import subprocess, shutil, zipfile, os

def main():
    # Install deps via Docker for Lambda compatibility
    subprocess.run([
        "docker", "run", "--rm",
        "-v", f"{os.getcwd()}:/var/task",
        "--platform", "linux/amd64",
        "public.ecr.aws/lambda/python:3.12",
        "/bin/sh", "-c",
        "pip install --target /var/task/lambda-package -r /var/task/requirements.txt"
    ], check=True)
    # Copy app files + create zip
    # ... creates lambda-deployment.zip
```

### AWS Resources Created
- **S3 Memory Bucket**: Stores conversation JSON files
- **S3 Frontend Bucket**: Hosts the Next.js static export
- **Lambda Function**: Runs the FastAPI backend
- **API Gateway HTTP API**: Routes requests to Lambda
- **CloudFront Distribution**: CDN with HTTPS

### Deploy Frontend to S3
```bash
cd frontend
echo "NEXT_PUBLIC_API_URL=https://YOUR-API-ID.execute-api.us-east-1.amazonaws.com" > .env.production
npm run build
aws s3 sync ./out s3://YOUR-FRONTEND-BUCKET/ --delete
```

---

## Module 8: AWS Bedrock Integration

### 🎯 Goal
Replace OpenAI with AWS Bedrock for cloud-native AI that stays within AWS.

### IAM Permissions Needed
Add to your IAM user group:
- `AmazonBedrockFullAccess`
- `CloudWatchFullAccess`
- `AmazonDynamoDBFullAccess`

### Bedrock Model IDs

| Model | ID | Use Case |
|-------|-----|---------|
| Nova Micro | `global.amazon.nova-2-micro-v1:0` | Simple Q&A, fast |
| Nova Lite | `global.amazon.nova-2-lite-v1:0` | General use (**recommended**) |
| Nova Pro | `global.amazon.nova-2-pro-v1:0` | Complex reasoning |

> **Tip:** Use `global.` prefix for cross-region inference (higher quotas). If issues, try `us.` or `eu.` prefix.

### Bedrock API in Python

```python
import boto3

bedrock_client = boto3.client(
    service_name="bedrock-runtime",
    region_name=os.getenv("DEFAULT_AWS_REGION", "us-east-1")
)

BEDROCK_MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "global.amazon.nova-2-lite-v1:0")

def call_bedrock(conversation, user_message):
    messages = []
    # Add system prompt
    messages.append({"role": "user", "content": [{"text": f"System: {prompt()}"}]})
    # Add conversation history (last 50 messages)
    for msg in conversation[-50:]:
        messages.append({"role": msg["role"], "content": [{"text": msg["content"]}]})
    # Add current message
    messages.append({"role": "user", "content": [{"text": user_message}]})

    response = bedrock_client.converse(
        modelId=BEDROCK_MODEL_ID,
        messages=messages,
        inferenceConfig={"maxTokens": 2000, "temperature": 0.7, "topP": 0.9}
    )
    return response["output"]["message"]["content"][0]["text"]
```

### CloudWatch Monitoring

```
# CloudWatch Insights query for Lambda performance
fields @timestamp, @duration
| filter @type = "REPORT"
| stats avg(@duration), min(@duration), max(@duration) by bin(5m)
```

### 💡 Key Concepts Learned
- **Bedrock**: AWS managed AI service (serverless, pay-per-request)
- **Converse API**: Unified API for all Bedrock models
- **Cross-region inference**: `global.` prefix for better availability
- **CloudWatch**: Monitor invocations, latency, errors, and costs

---

## Module 9: Terraform Infrastructure as Code

### 🎯 Goal
Automate all AWS infrastructure deployment with Terraform.

### Install Terraform

```bash
# Mac
brew tap hashicorp/tap && brew install hashicorp/tap/terraform

# Windows — download from developer.hashicorp.com/terraform/install

# Verify
terraform --version
```

### Terraform File Structure

```
terraform/
├── versions.tf         # Provider config
├── variables.tf        # Input variables
├── main.tf             # Core resources (S3, IAM, Lambda, API GW, CloudFront)
├── dns.tf              # Optional: Route53 + ACM custom domain
├── outputs.tf          # URLs and resource names
├── terraform.tfvars    # Default values (dev)
└── backend-setup.tf    # One-time remote state setup
```

### Key Terraform Concepts

**1. Provider Configuration** (`versions.tf`):
```hcl
terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 6.0" }
  }
}
provider "aws" {}
```

**2. Variables with Validation** (`variables.tf`):
```hcl
variable "environment" {
  description = "Environment name (dev, test, prod)"
  type        = string
  validation {
    condition     = contains(["dev", "test", "prod"], var.environment)
    error_message = "Must be: dev, test, or prod."
  }
}
```

**3. Resources** (`main.tf`):
```hcl
resource "aws_s3_bucket" "memory" {
  bucket = "${var.project_name}-${var.environment}-memory-${data.aws_caller_identity.current.account_id}"
  tags   = local.common_tags
}

resource "aws_lambda_function" "api" {
  filename         = "../backend/lambda-deployment.zip"
  function_name    = "${local.name_prefix}-api"
  role             = aws_iam_role.lambda_role.arn
  handler          = "lambda_handler.handler"
  runtime          = "python3.12"
  timeout          = var.lambda_timeout
  environment {
    variables = {
      S3_BUCKET        = aws_s3_bucket.memory.id
      USE_S3           = "true"
      BEDROCK_MODEL_ID = var.bedrock_model_id
    }
  }
}
```

**4. Outputs** (`outputs.tf`):
```hcl
output "api_gateway_url" {
  value = aws_apigatewayv2_api.main.api_endpoint
}
output "cloudfront_url" {
  value = "https://${aws_cloudfront_distribution.main.domain_name}"
}
```

### Terraform Workflow

```bash
cd terraform

# Initialize
terraform init

# Preview changes
terraform plan -var="project_name=twin" -var="environment=dev"

# Apply changes
terraform apply -var="project_name=twin" -var="environment=dev" -auto-approve

# Destroy everything
terraform destroy -var="project_name=twin" -var="environment=dev" -auto-approve
```

### Workspaces (Multi-Environment)

```bash
# Create separate environments
terraform workspace new dev
terraform workspace new test
terraform workspace new prod

# Switch between them
terraform workspace select dev

# Each workspace has isolated state!
terraform workspace list
```

### Remote State (S3 Backend)

```hcl
# One-time setup: S3 bucket + DynamoDB table for state locking
resource "aws_s3_bucket" "terraform_state" {
  bucket = "twin-terraform-state-${data.aws_caller_identity.current.account_id}"
}
resource "aws_dynamodb_table" "terraform_locks" {
  name         = "twin-terraform-locks"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "LockID"
  attribute { name = "LockID"; type = "S" }
}
```

### 💡 Key Concepts Learned
- **IaC**: Infrastructure defined in code = version controlled, repeatable, automated
- **State**: Terraform tracks what it created (maps config → real resources)
- **Workspaces**: Isolated environments (dev/test/prod) from the same code
- **Remote State**: S3 + DynamoDB for team collaboration and locking
- **`terraform plan`**: Preview before applying — always review!

---

## Module 10: CI/CD with GitHub Actions

### 🎯 Goal
Automate deployment with GitHub Actions + OIDC authentication.

### OIDC Authentication (No Long-lived Keys!)

```hcl
# terraform/github-oidc.tf — creates IAM role for GitHub Actions
resource "aws_iam_openid_connect_provider" "github" {
  url             = "https://token.actions.githubusercontent.com"
  client_id_list  = ["sts.amazonaws.com"]
  thumbprint_list = ["1b511abead59c6ce207077c0bf0e0043b1382612"]
}

resource "aws_iam_role" "github_actions" {
  name = "github-actions-twin-deploy"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Federated = aws_iam_openid_connect_provider.github.arn }
      Action    = "sts:AssumeRoleWithWebIdentity"
      Condition = {
        StringLike = {
          "token.actions.githubusercontent.com:sub" = "repo:sawanchouksey/AI-Cloud-DevOps:*"
        }
      }
    }]
  })
}
```

### GitHub Actions Workflow

**`.github/workflows/deploy.yml`**
```yaml
name: Deploy Digital Twin

on:
  push:
    branches: [main]
  workflow_dispatch:
    inputs:
      environment:
        description: 'Target environment'
        required: true
        default: 'dev'
        type: choice
        options: [dev, test, prod]

permissions:
  id-token: write
  contents: read

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Configure AWS (OIDC)
        uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: ${{ secrets.AWS_ROLE_ARN }}
          aws-region: us-east-1

      - uses: actions/setup-python@v5
        with: { python-version: '3.12' }

      - uses: astral-sh/setup-uv@v4

      - uses: actions/setup-node@v4
        with: { node-version: '20' }

      - uses: hashicorp/setup-terraform@v3
        with: { terraform_version: '1.10.0' }

      - name: Deploy
        working-directory: twin
        run: |
          chmod +x scripts/deploy.sh
          ./scripts/deploy.sh ${{ github.event.inputs.environment || 'dev' }}
```

# Ensure you are in the digital twin folder in your workspace
cd twin

# Note: Since this project is part of the AI-Cloud-DevOps repo,
# you don't need a separate remote for it. You can push changes 
# directly to your fork of the main repository.

### Add Secrets to GitHub
Go to: **Settings** → **Secrets and variables** → **Actions**
- `AWS_ROLE_ARN`: The IAM role ARN from the OIDC setup

### 💡 Key Concepts Learned
- **OIDC**: Modern auth — GitHub proves its identity to AWS with short-lived tokens
- **`workflow_dispatch`**: Manual triggers with input parameters
- **Environment protection**: Separate approval for prod deploys
- **Automated pipeline**: push → build Lambda → terraform apply → build frontend → sync S3

---

## Module 11: Advanced AI Agents

### 🎯 Goal
Build specialized AI agents (cybersecurity, multi-agent systems).

### Cybersecurity AI Agent
```bash
# Navigate to the cyber folder in your workspace
cd cyber
# Follow guides inside the folder
```

### Multi-Agent AI System
```bash
# Navigate to the alex folder in your workspace
cd alex
# Follow guides starting from 1_permissions.md
```

---

## Module 12: AWS Bedrock AgentCore

### 🎯 Goal
Deploy AI agents to production using AWS Bedrock AgentCore + Strands SDK.

### IAM Setup
Create group `AgentAccess` with policies:
- `AmazonBedrockFullAccess`
- `AWSCodeBuildAdminAccess`
- `BedrockAgentCoreFullAccess`

### Your First Agent

```python
from bedrock_agentcore import BedrockAgentCoreApp
from strands import Agent, tool
import math

app = BedrockAgentCoreApp()

@tool
def take_square_root(input_number: float):
    """Calculate the square root of the given number"""
    return str(math.sqrt(input_number))

agent = Agent(tools=[take_square_root])

@app.entrypoint
def invoke(payload):
    user_message = payload.get("prompt")
    result = agent(user_message)
    return result.message

if __name__ == "__main__":
    app.run()
```

### Deploy to AWS

```bash
# Install dependencies
uv sync

# Test locally
uv run first.py
# In another terminal:
curl -X POST http://localhost:8080/invocations \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Hello can you hear me??"}'

# Configure and deploy!
uv run agentcore configure -e first.py --region us-west-2
uv run agentcore launch
uv run agentcore invoke '{"prompt": "Calculate the square root of 1234567"}'
```

> **What AgentCore does automatically:** Builds a container → Pushes to ECR → Sets up IAM → Deploys runtime → Sends messages. It's like a whole week of work, in one minute!

### Advanced: Looper Agent with ToDo Tools

```python
from strands import Agent, tool
from pydantic import BaseModel, Field
from typing import List

class ToDoItem(BaseModel):
    description: str
    completed: bool = False

todos = []

@tool
def create_todos(descriptions: List[str]) -> str:
    """Add new todos from descriptions"""
    for desc in descriptions:
        todos.append(ToDoItem(description=desc))
    return get_todo_report()

@tool
def mark_complete(index: int) -> str:
    """Mark a todo complete (1-indexed)"""
    todos[index - 1].completed = True
    return get_todo_report()

agent = Agent(
    system_prompt="Use todo tools to plan steps, carry them out, and reply with the solution.",
    tools=[create_todos, mark_complete, list_todos]
)
```

### Code Interpreter Tool

```python
from bedrock_agentcore.tools.code_interpreter_client import CodeInterpreter

code_client = CodeInterpreter("us-west-2")

@tool
def execute_python(code: str) -> str:
    """Execute Python code in the code interpreter."""
    response = code_client.invoke("executeCode", {"language": "python", "code": code})
    # ... parse output
```

### 💡 Key Concepts Learned
- **Strands SDK**: Agent framework with `@tool` decorator for function calling
- **AgentCore**: AWS managed agent hosting (build → deploy → invoke in minutes)
- **Code Interpreter**: Run Python code in a sandbox from your agent
- **Observability**: View traces and sessions in AWS Console

---

## Foundation Guides

These Jupyter notebooks (`guides/` folder) cover fundamentals:

| Guide | Topic |
|-------|-------|
| `01_intro.ipynb` | Course introduction |
| `02_command_line.ipynb` | Terminal/PowerShell basics |
| `03_git_and_github.ipynb` | Version control with Git |
| `04_technical_foundations.ipynb` | Technical setup walkthrough |
| `05_notebooks.ipynb` | Jupyter notebook usage |
| `06_python_foundations.ipynb` | Python basics for AI |
| `07_vibe_coding_and_debugging.ipynb` | AI-assisted coding |
| `08_debugging.ipynb` | Debugging techniques |
| `09_ai_apis_and_ollama.ipynb` | OpenAI API + local models with Ollama |
| `10_intermediate_python.ipynb` | Advanced Python concepts |
| `11_async_python.ipynb` | Async/await patterns |
| `12_starting_your_project.ipynb` | Project planning |
| `13_frontend.ipynb` | Frontend fundamentals |
| `14_docker_terraform.ipynb` | Container + IaC overview |

---

## 🔑 Quick Reference: Essential Commands

### Python / uv
```bash
uv init --bare                    # Initialize Python project
uv python pin 3.12                # Set Python version
uv add -r requirements.txt        # Install from requirements file
uv run uvicorn server:app --reload # Run FastAPI dev server
uv run deploy.py                  # Build Lambda package
```

### Node.js / Next.js
```bash
npx create-next-app@latest NAME   # Create new Next.js project
npm install                        # Install dependencies
npm run dev                        # Start dev server
npm run build                      # Build for production
```

### Docker
```bash
docker build -t NAME .                    # Build image
docker run -p 8000:8000 -e KEY=VAL NAME   # Run container
docker build --platform linux/amd64 ...    # For AWS deployment
aws ecr get-login-password | docker login  # Auth to ECR
```

### Terraform
```bash
terraform init                     # Download providers & init backend
terraform plan                     # Preview changes
terraform apply -auto-approve      # Apply changes
terraform destroy -auto-approve    # Remove all resources
terraform workspace new dev        # Create new workspace
terraform workspace select prod    # Switch workspace
terraform output                   # Show outputs
```

### AWS CLI
```bash
aws configure                              # Set up credentials
aws s3 sync ./out s3://BUCKET/ --delete    # Sync files to S3
aws lambda update-function-code ...         # Update Lambda
aws sts get-caller-identity                 # Verify identity
```

### Vercel
```bash
vercel login                       # Authenticate
vercel .                           # Deploy (preview)
vercel --prod                      # Deploy to production
vercel env add KEY                 # Add environment variable
vercel dev                         # Local development
```

### Git
```bash
git init -b main                   # Initialize repo
git add . && git commit -m "msg"   # Stage & commit
git remote add origin URL          # Add remote
git push -u origin main            # Push to GitHub
```

---

## 🏗️ Architecture Evolution

```
Module 1-2:  Browser → Vercel (FastAPI + Next.js)
Module 3:    Browser → Vercel (+ Clerk Auth + Billing)
Module 4:    Browser → Vercel (+ Healthcare AI)
Module 5:    Browser → CloudFront → App Runner (Docker)
Module 6-7:  Browser → CloudFront → S3 Frontend → API GW → Lambda → S3 Memory
Module 8:    Browser → CloudFront → S3 → API GW → Lambda → Bedrock + S3
Module 9-10: Same, but automated with Terraform + GitHub Actions CI/CD
Module 12:   Browser → Bedrock AgentCore (fully managed agent hosting)
```

---

## 💰 Cost Management Tips

1. **Set AWS budget alerts** at $1, $5, $10
2. **Pause/destroy** environments when not in use
3. **Use Nova Micro** for testing (cheapest Bedrock model)
4. **App Runner**: Pause service when not needed (~$5/month when running)
5. **Lambda**: Pay only when invoked (essentially free for dev)
6. **S3**: Negligible cost for small projects
7. **CloudFront**: Free tier covers 1TB/month
8. **Always destroy** test/dev resources after learning

---

> **🎓 Congratulations!** By working through these modules, you've built real-world skills in AI engineering, cloud deployment, DevOps, and infrastructure automation — from `"Hello World"` to production AI agents on AWS.
