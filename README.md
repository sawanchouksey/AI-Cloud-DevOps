# AI-Cloud-DevOps

## 🚀 From Zero to AI Engineer — Deploy Gen AI & Agentic AI at Scale

![Course Image](assets/course.png)

A comprehensive, hands-on repository covering the full lifecycle of building, deploying, and operating AI-powered applications in the cloud. From your first API to production-grade Agentic AI on AWS — with Terraform IaC, CI/CD pipelines, and DevSecOps best practices.

---

### 🏗️ What's Inside

| Module | Topic | Technologies |
|--------|-------|-------------|
| [01](01-fastapi-vercel-deployment/) | FastAPI + Vercel Deployment | Python, FastAPI, Vercel CLI |
| [02](02-nextjs-fullstack-saas/) | Full-Stack AI SaaS | Next.js, React, TypeScript, SSE Streaming |
| [03](03-auth-and-subscriptions/) | Auth & Subscriptions | Clerk, JWT, JWKS, Billing |
| [04](04-healthcare-ai-app/) | Healthcare AI Application | Pydantic, Structured Prompts |
| [05](05-docker-aws-apprunner/) | Docker + AWS App Runner | Docker, ECR, IAM, App Runner |
| [06](06-ai-digital-twin/) | AI Digital Twin | Next.js App Router, OpenAI, Memory |
| [07](07-aws-lambda-s3-deployment/) | AWS Lambda + S3 + CloudFront | Lambda, API Gateway, S3, CloudFront |
| [08](08-aws-bedrock-integration/) | AWS Bedrock Integration | Bedrock, Nova Models, boto3 |
| [09](09-terraform-iac/) | Terraform IaC | HCL, Workspaces, Remote State |
| [10](10-cicd-github-actions/) | CI/CD with GitHub Actions | OIDC Auth, Multi-env Pipelines |
| [11](11-advanced-ai-agents/) | Advanced AI Agents | Cybersecurity Agent, Multi-Agent |
| [12](12-bedrock-agentcore/) | AWS Bedrock AgentCore | Strands SDK, Code Interpreter |

### 📚 Additional Resources

| Resource | Description |
|----------|-------------|
| [📖 Complete Course Guide](ai_devops_mlops_complete_guide.md) | All 12 modules consolidated into one searchable reference |
| [🏗️ Architecture & CI/CD Diagrams](architecture_cicd_diagrams.md) | Visual deployment architecture and pipeline diagrams |
| [🛠️ Digital Twin Project](twin/) | Complete deployable AI Digital Twin with Terraform IaC |
| [📓 Foundation Guides](guides/) | Python, Git, Docker, APIs, Debugging & more (Jupyter Notebooks) |

### 🏛️ Architecture Overview

```
Developer → GitHub → GitHub Actions (CI/CD)
                          ↓ OIDC Auth
                     AWS Cloud
                ┌─────────────────────────┐
                │  CloudFront (CDN/HTTPS)  │
                │     ↙            ↘       │
                │  S3 Frontend   API GW    │
                │  (Next.js)       ↓       │
                │              Lambda      │
                │             ↙      ↘     │
                │        Bedrock    S3     │
                │       (Nova AI)  (Memory)│
                └─────────────────────────┘
```

### 🔑 Key Technologies

`Python` · `FastAPI` · `Next.js` · `React` · `TypeScript` · `Tailwind CSS` · `Docker` · `AWS Lambda` · `API Gateway` · `S3` · `CloudFront` · `AWS Bedrock` · `Terraform` · `GitHub Actions` · `OIDC` · `Clerk Auth` · `Strands SDK` · `AgentCore`

### 🚀 Quick Start

```bash
# Clone the repo
git clone https://github.com/sawanchouksey/AI-Cloud-DevOps.git
cd AI-Cloud-DevOps

# Start with Module 01 or jump to the Digital Twin project
cd twin
```

See the [Complete Course Guide](ai_devops_mlops_complete_guide.md) for detailed instructions for every module.

### 🏛️ Architecture Overview

### 📜 License

See [LICENSE](LICENSE) for details.