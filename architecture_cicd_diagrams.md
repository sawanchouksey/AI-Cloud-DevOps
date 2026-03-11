# AI-Cloud-DevOps — Architecture & CI/CD Diagrams

---

## 1. AWS Deployment Architecture

![AWS Architecture Diagram](./assets/diagrams/aws_architecture_diagram.png)

### Detailed Architecture (Mermaid)

```mermaid
graph TB
    subgraph USER["👤 End User"]
        Browser[Web Browser]
    end

    subgraph CF["☁️ AWS CloudFront CDN"]
        CDN["CloudFront Distribution<br/>HTTPS + Caching + WAF"]
    end

    subgraph FRONTEND["📦 S3 Frontend Bucket"]
        StaticSite["Next.js 15 Static Export<br/>HTML / CSS / JS"]
    end

    subgraph API["🔌 API Gateway"]
        APIGW["HTTP API<br/>Routes: / , /chat , /health<br/>CORS Enabled"]
    end

    subgraph COMPUTE["⚡ AWS Lambda"]
        Lambda["FastAPI + Mangum<br/>Python 3.12<br/>256 MB / 30s timeout"]
    end

    subgraph AI["🧠 AWS Bedrock"]
        Nova["Nova Lite / Micro / Pro<br/>Converse API<br/>Cross-region inference"]
    end

    subgraph STORAGE["💾 S3 Memory Bucket"]
        Memory["Conversation History<br/>JSON per session<br/>UUID-based keys"]
    end

    subgraph IAM_BLOCK["🔐 IAM"]
        Role["Lambda Execution Role<br/>• AWSLambdaBasicExecutionRole<br/>• AmazonBedrockFullAccess<br/>• AmazonS3FullAccess"]
    end

    subgraph STATE["📋 Terraform State"]
        S3State["S3 State Bucket<br/>Versioned + Encrypted"]
        DDB["DynamoDB Lock Table<br/>Prevents concurrent changes"]
    end

    Browser -->|"HTTPS Request"| CDN
    CDN -->|"Static Assets"| StaticSite
    CDN -->|"API Calls (/chat, /health)"| APIGW
    APIGW -->|"Invoke"| Lambda
    Lambda -->|"Converse API"| Nova
    Lambda -->|"Read/Write Sessions"| Memory
    Lambda -.->|"Assumes"| Role

    style CF fill:#1a73e8,color:#fff
    style FRONTEND fill:#3f8624,color:#fff
    style API fill:#ff9900,color:#000
    style COMPUTE fill:#ff9900,color:#000
    style AI fill:#8b5cf6,color:#fff
    style STORAGE fill:#3f8624,color:#fff
    style IAM_BLOCK fill:#dd3522,color:#fff
    style STATE fill:#6b7280,color:#fff
```

---

## 2. CI/CD Pipeline Workflow

![CI/CD Workflow Diagram](./assets/diagrams/cicd_workflow_diagram.png)

### Detailed CI/CD Flow (Mermaid)

```mermaid
flowchart LR
    subgraph TRIGGER["🔔 Triggers"]
        Push["Push to main<br/>(auto → dev)"]
        Manual["Manual Dispatch<br/>(select: dev/test/prod)"]
    end

    subgraph AUTH["🔐 Authenticate"]
        OIDC["GitHub OIDC Token"]
        AssumeRole["Assume IAM Role<br/>via sts:AssumeRoleWithWebIdentity"]
    end

    subgraph SETUP["🔧 Setup Tools"]
        Python["Python 3.12"]
        Node["Node.js 20"]
        TF["Terraform 1.10"]
        UV["uv (package mgr)"]
    end

    subgraph BUILD["📦 Build Backend"]
        Deps["Install deps via Docker<br/>(Lambda-compatible)"]
        Zip["Create lambda-deployment.zip"]
    end

    subgraph INFRA["☁️ Terraform Apply"]
        Init["terraform init<br/>(S3 backend)"]
        WS["workspace select<br/>(dev/test/prod)"]
        Apply["terraform apply<br/>→ S3, IAM, Lambda,<br/>  API GW, CloudFront"]
    end

    subgraph DEPLOY["🚀 Deploy Frontend"]
        NPM["npm install"]
        NextBuild["npm run build<br/>(static export)"]
        Sync["aws s3 sync<br/>→ Frontend bucket"]
    end

    subgraph OUTPUT["✅ Complete"]
        URLs["Output URLs:<br/>• API Gateway<br/>• CloudFront<br/>• S3 Buckets"]
    end

    Push --> AUTH
    Manual --> AUTH
    OIDC --> AssumeRole
    AUTH --> SETUP
    SETUP --> BUILD
    Deps --> Zip
    BUILD --> INFRA
    Init --> WS --> Apply
    INFRA --> DEPLOY
    NPM --> NextBuild --> Sync
    DEPLOY --> OUTPUT

    style TRIGGER fill:#7c3aed,color:#fff
    style AUTH fill:#ea580c,color:#fff
    style SETUP fill:#2563eb,color:#fff
    style BUILD fill:#16a34a,color:#fff
    style INFRA fill:#d97706,color:#fff
    style DEPLOY fill:#0891b2,color:#fff
    style OUTPUT fill:#16a34a,color:#fff
```

---

## 3. Terraform Resource Dependency Graph

```mermaid
graph TB
    CallerID["data.aws_caller_identity"] --> S3Mem["S3 Memory Bucket"]
    CallerID --> S3Front["S3 Frontend Bucket"]

    IAMRole["IAM Lambda Role"] --> PolicyBasic["Policy: BasicExecution"]
    IAMRole --> PolicyBedrock["Policy: BedrockFullAccess"]
    IAMRole --> PolicyS3["Policy: S3FullAccess"]

    S3Mem --> Lambda["Lambda Function"]
    IAMRole --> Lambda
    Lambda --> LambdaPerm["Lambda Permission<br/>(API GW invoke)"]

    Lambda --> APIGW["API Gateway HTTP API"]
    APIGW --> Stage["API GW Stage<br/>(auto-deploy)"]
    APIGW --> Route1["Route: GET /"]
    APIGW --> Route2["Route: POST /chat"]
    APIGW --> Route3["Route: GET /health"]

    S3Front --> BucketPolicy["Bucket Policy<br/>(CloudFront OAC)"]
    S3Front --> CF["CloudFront Distribution"]
    Stage --> CF

    CF --> DNS{"Custom Domain?"}
    DNS -->|Yes| ACM["ACM Certificate"]
    DNS -->|Yes| R53["Route53 Records"]
    DNS -->|No| Done["✅ Deploy Complete"]
    ACM --> R53 --> Done

    style Lambda fill:#ff9900,color:#000
    style APIGW fill:#ff9900,color:#000
    style CF fill:#1a73e8,color:#fff
    style S3Mem fill:#3f8624,color:#fff
    style S3Front fill:#3f8624,color:#fff
    style IAMRole fill:#dd3522,color:#fff
```

---

## 4. Data Flow — User Chat Request

```mermaid
sequenceDiagram
    participant U as 👤 User Browser
    participant CF as ☁️ CloudFront
    participant S3F as 📦 S3 Frontend
    participant APIGW as 🔌 API Gateway
    participant L as ⚡ Lambda
    participant S3M as 💾 S3 Memory
    participant B as 🧠 Bedrock

    U->>CF: GET / (page load)
    CF->>S3F: Fetch static HTML/JS/CSS
    S3F-->>CF: Static assets
    CF-->>U: Rendered chat UI

    U->>CF: POST /chat {message, session_id}
    CF->>APIGW: Forward API request
    APIGW->>L: Invoke Lambda

    L->>S3M: Load conversation history
    S3M-->>L: Previous messages (JSON)

    L->>B: converse() with history + new message
    B-->>L: AI response text

    L->>S3M: Save updated conversation
    L-->>APIGW: {response, session_id}
    APIGW-->>CF: Response
    CF-->>U: Display AI reply
```

---

## 5. Infrastructure Teardown Flow

```mermaid
flowchart TB
    Start["🗑️ Destroy triggered<br/>(manual only)"] --> Auth["OIDC Auth → AWS"]
    Auth --> Init["terraform init<br/>(S3 backend config)"]
    Init --> WS["Select workspace<br/>(dev/test/prod)"]

    WS --> EmptyS3["Empty S3 Buckets"]
    EmptyS3 --> EmptyFront["aws s3 rm s3://frontend-bucket --recursive"]
    EmptyS3 --> EmptyMem["aws s3 rm s3://memory-bucket --recursive"]

    EmptyFront --> Destroy["terraform destroy -auto-approve"]
    EmptyMem --> Destroy

    Destroy --> Removed["Resources Removed:<br/>• Lambda Function<br/>• API Gateway<br/>• CloudFront Distribution<br/>• S3 Buckets<br/>• IAM Role + Policies"]

    Removed --> CleanWS["terraform workspace delete ENV"]

    style Start fill:#dc2626,color:#fff
    style Destroy fill:#dc2626,color:#fff
    style Removed fill:#f59e0b,color:#000
    style CleanWS fill:#16a34a,color:#fff
```

---

## 6. Environment Strategy

```mermaid
graph LR
    subgraph DEV["🟢 dev"]
        D1["twin-dev-frontend-*"]
        D2["twin-dev-memory-*"]
        D3["twin-dev-api (Lambda)"]
    end

    subgraph TEST["🟡 test"]
        T1["twin-test-frontend-*"]
        T2["twin-test-memory-*"]
        T3["twin-test-api (Lambda)"]
    end

    subgraph PROD["🔴 prod"]
        P1["twin-prod-frontend-*"]
        P2["twin-prod-memory-*"]
        P3["twin-prod-api (Lambda)"]
    end

    Main["git push main"] -->|auto| DEV
    Manual1["workflow_dispatch"] -->|manual| TEST
    Manual2["workflow_dispatch<br/>+ approval"] -->|manual| PROD

    style DEV fill:#16a34a,color:#fff
    style TEST fill:#ca8a04,color:#fff
    style PROD fill:#dc2626,color:#fff
```

> [!IMPORTANT]
> Each environment is **completely isolated** via Terraform workspaces. They share the same code but have separate S3 buckets, Lambda functions, API Gateways, and CloudFront distributions. The naming convention is `${project}-${environment}-${resource}-${account_id}`.
