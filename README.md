Production-grade Python CI/CD project using GitHub Actions, Docker, AWS ECR and EKS
Cloud DevOps portfolio project
Resume-ready
![img.png](img.png)

Let's build a complete, hands-on project that you can publish on GitHub and explain in Cloud DevOps Engineer interviews.

Project title: Production-Ready Python FastAPI Deployment on AWS EKS using GitHub Actions CI/CD

We will simulate a real software company that runs an e-commerce API. Whenever a developer pushes code to GitHub, GitHub Actions automatically tests, scans, builds, and deploys the application to AWS.

The project will demonstrate skills in:
- Python application development.
- GitHub Actions workflows.
- Docker and container security.
- AWS IAM and OIDC authentication.
- AWS ECR.
- Terraform infrastructure as code.
- AWS EKS and Kubernetes.
- Helm deployment.
- Prometheus and Grafana monitoring.
- Automated deployment verification and rollback.
1. Real-world project architecture
   medium.com
   Our deployment workflow:
   GitHub Repository

Developer → Push code → Pull Request
GitHub Actions CI

Lint → Unit test → SAST → Dependency scan → Docker build → Trivy scan
AWS IAM OIDC → AWS ECR

Temporary credentials → Publish immutable image
GitOps / Helm

Update approved deployment image → ArgoCD
AWS EKS

Kubernetes Deployment → Pods → Services
Monitoring and Operations

Prometheus → Grafana → Alerts → Incident response
We will use a two-repository GitOps design:
1. python-ecommerce-api — application source code and GitHub Actions CI/CD.
2. python-ecommerce-gitops — Helm deployment configuration monitored by ArgoCD.
   This separates application builds from production deployment configuration.
2. Technology stack
   Category	Technology
   Programming	Python 3.12
   Framework	FastAPI
   Unit testing	Pytest
   Code quality	Ruff
   Security	Bandit, pip-audit, Trivy
   CI/CD	GitHub Actions
   Containerization	Docker
   Registry	AWS ECR
   Cloud	AWS
   Authentication	GitHub OIDC
   Infrastructure	Terraform
   Orchestration	Kubernetes / EKS
   Deployment	Helm + ArgoCD
   Monitoring	Prometheus + Grafana
3. Create the GitHub project
   Create a GitHub repository named:

python-ecommerce-api

On your Mac terminal:
mkdir python-ecommerce-api

cd python-ecommerce-api

mkdir -p app
mkdir -p tests
mkdir -p .github/workflows
mkdir -p terraform
mkdir -p helm/templates
mkdir -p scripts
Project structure:
python-ecommerce-api/
│
├── app/
│   ├── __init__.py
│   └── main.py
│
├── tests/
│   └── test_main.py
│
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── cd.yml
│
├── terraform/
│   ├── main.tf
│   ├── variables.tf
│   ├── outputs.tf
│   └── versions.tf
│
├── helm/
│   ├── Chart.yaml
│   ├── values.yaml
│   └── templates/
│       ├── deployment.yaml
│       ├── service.yaml
│       └── hpa.yaml
│
├── scripts/
├── Dockerfile
├── .dockerignore
├── requirements.txt
├── requirements-dev.txt
├── .gitignore
└── README.md
4. Build the Python FastAPI application
   Create app/main.py:
   from datetime import datetime, timezonefrom fastapi import FastAPI, HTTPExceptionfrom pydantic import BaseModel, Fieldapp = FastAPI(    title="Production E-Commerce API",    description="Cloud-native product management API",    version="1.0.0")class Product(BaseModel):    id: int    name: str = Field(min_length=2, max_length=100)    price: float = Field(gt=0)products = [    Product(id=1, name="Laptop", price=1200),    Product(id=2, name="Keyboard", price=80),    Product(id=3, name="Monitor", price=350)]@app.get("/")def home():    return {        "application": "E-Commerce API",
   This API provides four endpoints:
   Endpoint	Purpose
   /	Application information
   /health	Health check
   /api/products	List all products
   /api/products/1	Get an individual product
   For this portfolio exercise, products are stored in memory. A real e-commerce system would use a persistent database such as PostgreSQL or Amazon RDS.

Create requirements.txt:
fastapi
uvicorn[standard]
pydantic
Create requirements-dev.txt:
-r requirements.txt
pytest
httpx
ruff
bandit
pip-audit
For repeatable production builds, pin dependencies and use a committed lock file.
5. Write automated unit tests
   Create tests/test_main.py:
   from fastapi.testclient import TestClientfrom app.main import appclient = TestClient(app)def test_home():    response = client.get("/")    assert response.status_code == 200    assert response.json()["status"] == "running"def test_health():    response = client.get("/health")    assert response.status_code == 200    assert response.json()["status"] == "healthy"def test_get_products():    response = client.get("/api/products")    assert response.status_code == 200    assert response.json()["count"] == 3def test_get_product():    response = client.get("/api/products/1")
   Run locally:
   python3 -m venv .venv

source .venv/bin/activate

pip install -r requirements-dev.txt

pytest -v
Expected:
5 passed
6. Create a production-oriented Dockerfile
   Create Dockerfile:

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN groupadd --system appgroup && \
useradd --system --gid appgroup appuser

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/

USER appuser

EXPOSE 8000

CMD ["uvicorn", "app.main:app", \
"--host", "0.0.0.0", \
"--port", "8000"]

Create .dockerignore:
.git
.github
.venv
__pycache__
.pytest_cache
.env
*.pyc
tests
terraform
Build and run:
docker build -t python-ecommerce-api:1.0 .

docker run -d \
--name ecommerce-api \
-p 8000:8000 \
python-ecommerce-api:1.0
Test:
curl http://localhost:8000/health

curl http://localhost:8000/api/products
Open API documentation:
FastAPI Swagger UI (after starting the container)7. Create the GitHub Actions CI pipeline
Now we automate the development process.

Create .github/workflows/ci.yml:

This workflow runs on every pull request and push to main. It tests code, performs security checks, and builds the Docker image. AWS deployment will be handled by a separate workflow.

name: Python Application CI

on:
pull_request:
branches: [main]

push:
branches: [main]

workflow_dispatch:

permissions:
contents: read

concurrency:
group: python-ci-${{ github.ref }}
cancel-in-progress: true

jobs:

# 1. Code quality
lint:
name: Python Lint
runs-on: ubuntu-latest

    steps:
      - name: Checkout source
        uses: actions/checkout@v6

      - name: Setup Python
        uses: actions/setup-python@v6
        with:
          python-version: "3.12"

      - name: Install Ruff
        run: pip install ruff

      - name: Run lint
        run: ruff check app tests

# 2. Unit testing
test:
name: Unit Tests
runs-on: ubuntu-latest

    steps:
      - name: Checkout source
        uses: actions/checkout@v6

      - name: Setup Python
        uses: actions/setup-python@v6
        with:
          python-version: "3.12"
          cache: pip

      - name: Install dependencies
        run: pip install -r requirements-dev.txt

      - name: Run tests
        run: pytest -v --junitxml=report.xml

      - name: Upload test report
        if: always()
        uses: actions/upload-artifact@v6
        with:
          name: pytest-report
          path: report.xml

# 3. Dependency security
dependency-security:
name: Dependency Security
runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v6

      - uses: actions/setup-python@v6
        with:
          python-version: "3.12"

      - name: Install security tools
        run: pip install bandit pip-audit

      - name: Scan Python code
        run: bandit -r app

      - name: Scan dependencies
        run: pip-audit -r requirements.txt

# 4. Docker build validation
docker-build:
name: Docker Build
runs-on: ubuntu-latest

    needs:
      - lint
      - test
      - dependency-security

    steps:
      - uses: actions/checkout@v6

      - name: Build Docker image
        run: |
          docker build \
            -t python-ecommerce-api:${{ github.sha }} .

      - name: Verify Docker image
        run: |
          docker image inspect \
            python-ecommerce-api:${{ github.sha }}

      - name: Test container
        run: |
          docker run -d \
            --name ecommerce-test \
            -p 8000:8000 \
            python-ecommerce-api:${{ github.sha }}

          for i in $(seq 1 20); do
            if curl -fsS http://localhost:8000/health; then
              exit 0
            fi
            sleep 2
          done

          docker logs ecommerce-test
          exit 1

      - name: Cleanup
        if: always()
        run: docker rm -f ecommerce-test || true

What happens in this pipeline?
Job	What it checks
Lint	Python coding standards
Test	Application functionality
Dependency security	Vulnerable packages
Docker build	Container builds correctly
Container test	API starts and responds
Test it by pushing your project to GitHub.
git init

git add .

git commit -m "Initial production Python API"

git branch -M main

git remote add origin \
https://github.com/YOUR_USERNAME/python-ecommerce-api.git

git push -u origin main
Go to:

GitHub → Your repository → Actions.

You should see the workflow execute.
ericmjl.github.io
8. Create AWS ECR repository
   Now we will configure AWS to store the Docker images.

Your AWS region will be us-west-2.

Check AWS authentication:
aws sts get-caller-identity
Create ECR:
aws ecr create-repository \
--repository-name python-ecommerce-api \
--image-tag-mutability IMMUTABLE \
--image-scanning-configuration scanOnPush=true \
--region us-west-2
Get your AWS account ID:
aws sts get-caller-identity \
--query Account \
--output text
Your ECR repository URL will look like:
ACCOUNT_ID.dkr.ecr.us-west-2.amazonaws.com/python-ecommerce-api
Authenticate locally:
aws ecr get-login-password \
--region us-west-2 | \
docker login \
--username AWS \
--password-stdin ACCOUNT_ID.dkr.ecr.us-west-2.amazonaws.com
9. Configure GitHub Actions authentication using AWS OIDC
   This is an important interview topic.

Never store permanent AWS access keys in your GitHub repository.

Instead, GitHub Actions requests a temporary identity token and AWS STS exchanges it for temporary AWS credentials.
devopscube.com
GitHub's official recommendation supports this approach, with id-token: write and a tightly restricted IAM trust policy. GitHub Docs+2

Step 9.1: Create GitHub OIDC identity provider
Go to AWS:
1. Open IAM.
2. Select Identity providers.
3. Add provider.
4. Select OpenID Connect.
   Use:
   Setting	Value
   Provider URL	https://token.actions.githubusercontent.com
   Audience	sts.amazonaws.com
   If the provider already exists in your AWS account, reuse it.
   Step 9.2: Create IAM role
   Create an IAM role named:
   GitHubActionsECRRole
   Choose Web Identity as the trusted entity.

Use the GitHub OIDC provider.
Step 9.3: Configure the trust policy
Replace YOUR_USERNAME with your GitHub account.

For a repository-based trust policy:
{
"Version": "2012-10-17",
"Statement": [
{
"Effect": "Allow",
"Principal": {
"Federated": "arn:aws:iam::ACCOUNT_ID:oidc-provider/token.actions.githubusercontent.com"
},
"Action": "sts:AssumeRoleWithWebIdentity",
"Condition": {
"StringEquals": {
"token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
"token.actions.githubusercontent.com:sub": "repo:YOUR_USERNAME/python-ecommerce-api:ref:refs/heads/main"
}
}
}
]
}
For a GitHub repository created under newer immutable subject-claim configurations, verify the actual OIDC sub claim and use the corresponding organization and repository identifiers in the policy. Also account for environment-based subject claims if you use GitHub deployment environments.
Step 9.4: Attach ECR permissions
Create a custom IAM policy with these actions, scoped to your ECR repository:
{
"Version": "2012-10-17",
"Statement": [
{
"Effect": "Allow",
"Action": [
"ecr:GetAuthorizationToken"
],
"Resource": "*"
},
{
"Effect": "Allow",
"Action": [
"ecr:BatchCheckLayerAvailability",
"ecr:CompleteLayerUpload",
"ecr:InitiateLayerUpload",
"ecr:PutImage",
"ecr:UploadLayerPart"
],
"Resource": "arn:aws:ecr:us-west-2:ACCOUNT_ID:repository/python-ecommerce-api"
}
]
}
Attach this policy to GitHubActionsECRRole.

Do not attach AdministratorAccess.
Step 9.5: Add GitHub repository variables
Open:

GitHub → Repository → Settings → Secrets and variables → Actions.

Create these repository variables:
Variable	Example
AWS_ROLE_ARN	arn:aws:iam::123456789012:role/GitHubActionsECRRole
AWS_REGION	us-west-2
ECR_REPOSITORY	python-ecommerce-api
These are configuration values, not long-lived credentials.
10. Create the Docker image publishing workflow
    Create .github/workflows/cd.yml.

This workflow:
1. Runs after successful CI on the protected main branch.
2. Authenticates to AWS through OIDC.
3. Builds a Docker image.
4. Scans the image with Trivy.
5. Pushes the immutable image to ECR.
6. Records the image digest.

name: Build and Publish to AWS ECR

on:
push:
branches: [main]

workflow_dispatch:

permissions:
contents: read

concurrency:
group: ecommerce-production-publish
cancel-in-progress: false

jobs:
publish:
name: Build, Scan and Publish
runs-on: ubuntu-latest

    permissions:
      contents: read
      id-token: write

    steps:
      - name: Checkout
        uses: actions/checkout@v6

      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v6
        with:
          role-to-assume: ${{ vars.AWS_ROLE_ARN }}
          aws-region: ${{ vars.AWS_REGION }}

      - name: Verify AWS identity
        run: aws sts get-caller-identity

      - name: Login to Amazon ECR
        id: login-ecr
        uses: aws-actions/amazon-ecr-login@v2

      - name: Build image
        env:
          REGISTRY: ${{ steps.login-ecr.outputs.registry }}
          REPOSITORY: ${{ vars.ECR_REPOSITORY }}
          IMAGE_TAG: ${{ github.sha }}
        run: |
          docker build \
            -t "$REGISTRY/$REPOSITORY:$IMAGE_TAG" .

      - name: Scan image with Trivy
        uses: aquasecurity/trivy-action@0.33.1
        with:
          image-ref: ${{ steps.login-ecr.outputs.registry }}/${{ vars.ECR_REPOSITORY }}:${{ github.sha }}
          format: table
          exit-code: "1"
          ignore-unfixed: true
          vuln-type: os,library
          severity: CRITICAL,HIGH

      - name: Push image to ECR
        env:
          REGISTRY: ${{ steps.login-ecr.outputs.registry }}
          REPOSITORY: ${{ vars.ECR_REPOSITORY }}
          IMAGE_TAG: ${{ github.sha }}
        run: |
          docker push "$REGISTRY/$REPOSITORY:$IMAGE_TAG"

      - name: Get image digest
        env:
          REGISTRY: ${{ steps.login-ecr.outputs.registry }}
          REPOSITORY: ${{ vars.ECR_REPOSITORY }}
          IMAGE_TAG: ${{ github.sha }}
        run: |
          aws ecr describe-images \
            --repository-name "$REPOSITORY" \
            --image-ids imageTag="$IMAGE_TAG" \
            --query 'imageDetails[0].imageDigest' \
            --output text

One important adjustment: the Trivy scan needs a locally built image. The image tag used in the scan must be the same as the locally built image. The workflow above uses the ECR registry-qualified tag, so the build step creates that tag locally before scanning.

For a hardened production repository, pin every third-party GitHub Action to a reviewed full commit SHA instead of relying only on version tags. Verify the Trivy action version against its upstream releases before using it.

Expected outcome:
GitHub Actions
|
v
AWS OIDC Authentication
|
v
Docker Build
|
v
Trivy Security Scan
|
v
AWS ECR
|
v
Image published
11. Create the Kubernetes deployment using Helm
    Now we need to run our application on AWS EKS.

First check your EKS cluster:
aws eks list-clusters --region us-west-2
Configure Kubernetes access:
aws eks update-kubeconfig \
--region us-west-2 \
--name YOUR_EKS_CLUSTER
Check nodes:
kubectl get nodes
Required
All worker nodes should be Ready before proceeding.
Step 11.1: Create Helm chart
Create helm/Chart.yaml:
apiVersion: v2
name: python-ecommerce-api
description: Production Python FastAPI application
type: application
version: 1.0.0
appVersion: "1.0.0"
Create helm/values.yaml:
replicaCount: 3

image:
repository: YOUR_ACCOUNT_ID.dkr.ecr.us-west-2.amazonaws.com/python-ecommerce-api
tag: "REPLACE_WITH_COMMIT_SHA"
pullPolicy: IfNotPresent

service:
type: ClusterIP
port: 80
targetPort: 8000

resources:
requests:
cpu: 100m
memory: 128Mi
limits:
cpu: 500m
memory: 512Mi

autoscaling:
enabled: true
minReplicas: 3
maxReplicas: 10
cpuUtilization: 70
Create helm/templates/deployment.yaml:
apiVersion: apps/v1
kind: Deployment

metadata:
name: python-ecommerce-api

spec:
replicas: {{ .Values.replicaCount }}

strategy:
type: RollingUpdate
rollingUpdate:
maxSurge: 1
maxUnavailable: 0

selector:
matchLabels:
app: python-ecommerce-api

template:
metadata:
labels:
app: python-ecommerce-api

    spec:
      containers:
        - name: python-api

          image: "{{ .Values.image.repository }}:{{ .Values.image.tag }}"

          ports:
            - containerPort: 8000

          resources:
            {{- toYaml .Values.resources | nindent 12 }}

          readinessProbe:
            httpGet:
              path: /health
              port: 8000
            initialDelaySeconds: 5
            periodSeconds: 10

          livenessProbe:
            httpGet:
              path: /health
              port: 8000
            initialDelaySeconds: 15
            periodSeconds: 20
Create helm/templates/service.yaml:
apiVersion: v1
kind: Service

metadata:
name: python-ecommerce-api

spec:
type: {{ .Values.service.type }}

selector:
app: python-ecommerce-api

ports:
- port: {{ .Values.service.port }}
targetPort: {{ .Values.service.targetPort }}
protocol: TCP
Create helm/templates/hpa.yaml:
{{- if .Values.autoscaling.enabled }}
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler

metadata:
name: python-ecommerce-api

spec:
scaleTargetRef:
apiVersion: apps/v1
kind: Deployment
name: python-ecommerce-api

minReplicas: {{ .Values.autoscaling.minReplicas }}
maxReplicas: {{ .Values.autoscaling.maxReplicas }}

metrics:
- type: Resource
resource:
name: cpu
target:
type: Utilization
averageUtilization: {{ .Values.autoscaling.cpuUtilization }}
{{- end }}
Validate the chart:
helm lint helm/

helm template ecommerce-api helm/
The HPA requires Metrics Server and sufficient worker-node capacity.
12. Connect GitHub Actions with ArgoCD
    Our deployment strategy is GitOps.

GitHub Actions publishes the image and updates the Helm values file. ArgoCD detects the Git change and synchronizes the application to EKS.
Step 12.1: Install ArgoCD
kubectl create namespace argocd

kubectl apply -n argocd \
--server-side --force-conflicts \
-f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
Check:
kubectl get pods -n argocd
Step 12.2: Create ArgoCD application
Create argocd/application.yaml:
apiVersion: argoproj.io/v1alpha1
kind: Application

metadata:
name: python-ecommerce-api
namespace: argocd

spec:
project: default

source:
repoURL: https://github.com/YOUR_USERNAME/python-ecommerce-api.git
targetRevision: main
path: helm

destination:
server: https://kubernetes.default.svc
namespace: ecommerce

syncPolicy:
automated:
prune: true
selfHeal: true

    syncOptions:
      - CreateNamespace=true
Create the argocd directory if you haven't already:
mkdir -p argocd
Apply:
kubectl apply -f argocd/application.yaml
For a private GitHub repository, configure repository credentials in ArgoCD. In production, use a dedicated ArgoCD project, least-privilege RBAC, protected deployment environments, and controlled production approvals.
Step 12.3: Automatically update Helm image version
Add this step after the ECR publishing step in cd.yml:
- name: Update Helm image tag
env:
IMAGE_TAG: ${{ github.sha }}
run: |
sudo apt-get update
sudo apt-get install -y curl

          curl -fsSL \
            https://github.com/mikefarah/yq/releases/latest/download/yq_linux_amd64 \
            -o /tmp/yq

          sudo install /tmp/yq /usr/local/bin/yq

          yq -i '.image.tag = strenv(IMAGE_TAG)' \
            helm/values.yaml

          git config user.name "github-actions[bot]"
          git config user.email \
            "41898282+github-actions[bot]@users.noreply.github.com"

          git add helm/values.yaml

          if ! git diff --cached --quiet; then
            git commit -m "Deploy image ${IMAGE_TAG} [skip ci]"
            git push origin HEAD:main
          fi
For this step, change the workflow-level permissions to:
permissions:
contents: write
The AWS publishing job should still have only the permissions it needs. For stronger production security, move the image-tag update to a separate job with contents: write, pin the yq binary to a verified release and checksum, and use a protected deployment environment.

ArgoCD will then see the updated image tag in Git and deploy the new application version.
13. Verify the deployment
    Run:
    kubectl get applications -n argocd

kubectl get pods -n ecommerce

kubectl get deployments -n ecommerce

kubectl get services -n ecommerce
Check rollout:
kubectl rollout status \
deployment/python-ecommerce-api \
-n ecommerce
Check logs:
kubectl logs \
deployment/python-ecommerce-api \
-n ecommerce \
--tail=100
Test the API:
kubectl port-forward \
svc/python-ecommerce-api \
8000:80 \
-n ecommerce
Then:
curl http://localhost:8000/health

curl http://localhost:8000/api/products
Expected health response:
{
"status": "healthy",
"timestamp": "2026-12-07T..."
}
14. Add production monitoring
    Install Prometheus and Grafana:
    helm repo add prometheus-community \
    https://prometheus-community.github.io/helm-charts

helm repo update

kubectl create namespace monitoring

helm install monitoring \
prometheus-community/kube-prometheus-stack \
--namespace monitoring
Access Grafana:
kubectl port-forward \
svc/monitoring-grafana \
3000:80 \
-n monitoring
Open Grafana.
grafana.com
Monitor these production metrics:
Metric	Why it matters
CPU utilization	Detect high workload
Memory usage	Detect memory pressure
Pod restarts	Identify application crashes
HTTP 5xx	Detect application errors
API latency	Identify slow responses
Request throughput	Measure application traffic
Note that the Kubernetes dashboards provide infrastructure metrics, but application-level HTTP latency and error rates require FastAPI instrumentation, such as Prometheus Python client or OpenTelemetry instrumentation.

Add alerts for high error rates, unavailable replicas, elevated latency, and node resource pressure.
15. Simulate a real production incident and rollback
    This is an excellent interview exercise.

Scenario: A developer introduces a bug in the product API. The new release passes basic tests but causes production problems.

Your operational procedure:
1. Identify the failed health check or elevated error rate.
2. Inspect Grafana dashboards.
3. Check application logs.
4. Identify the deployment commit and image digest.
5. Revert the GitOps deployment commit.
6. Allow ArgoCD to restore the previous image.
7. Verify the application health endpoint.
8. Record the incident and root cause.
   Commands:
   kubectl get pods -n ecommerce

kubectl describe deployment \
python-ecommerce-api \
-n ecommerce

kubectl rollout history \
deployment/python-ecommerce-api \
-n ecommerce
The preferred rollback in this GitOps architecture is a Git revert:
git log --oneline

git revert BAD_DEPLOYMENT_COMMIT

git push origin main
ArgoCD will reconcile the cluster to the previous desired image version.

Don't rely on a manual kubectl rollout undo as the permanent fix when ArgoCD self-healing is enabled; it may restore the Git-defined version immediately.
16. Make the pipeline production-safe
    There is one important improvement to make before considering the pipeline complete.

The deployment workflow should not publish an image simply because a commit was pushed. It should publish only after the CI workflow succeeds.

Update the beginning of .github/workflows/cd.yml:
name: Build and Publish to AWS ECR

on:
workflow_run:
workflows: ["Python Application CI"]
types: [completed]
branches: [main]

permissions:
contents: read

jobs:
publish:
if: github.event.workflow_run.conclusion == 'success'
runs-on: ubuntu-latest

    permissions:
      contents: read
      id-token: write

    env:
      IMAGE_TAG: ${{ github.event.workflow_run.head_sha }}
In the checkout step, use the exact commit that passed CI:
- name: Checkout tested commit
uses: actions/checkout@v6
with:
ref: ${{ github.event.workflow_run.head_sha }}
Use IMAGE_TAG from the workflow run's commit SHA in all build, scan, push, and Helm update steps.

Also add a GitHub Environment named production, configure required reviewers if your GitHub plan supports them, and use environment-scoped AWS permissions for production releases.
Additional hardening
Before a real customer-facing release, implement:
- Full-SHA pinning for third-party GitHub Actions.
- Docker image signing with Cosign.
- SBOM generation using Syft.
- Container image digest deployment instead of relying only on tags.
- Terraform plan review and protected infrastructure changes.
- Separate development, staging, and production environments.
- Kubernetes NetworkPolicies and least-privilege RBAC.
- Encrypted backups and disaster recovery.
- Database migration and recovery procedures.
- Load testing and documented service-level objectives.
  For GitHub Actions security and AWS OIDC, use the official documentation: GitHub Actions AWS OIDC. GitHub Docs+1

17. Your final repository
    Your completed repository should look like this:
    python-ecommerce-api/
    │
    ├── app/
    │   ├── __init__.py
    │   └── main.py
    │
    ├── tests/
    │   └── test_main.py
    │
    ├── .github/
    │   └── workflows/
    │       ├── ci.yml
    │       └── cd.yml
    │
    ├── terraform/
    │   ├── main.tf
    │   ├── variables.tf
    │   ├── outputs.tf
    │   └── versions.tf
    │
    ├── helm/
    │   ├── Chart.yaml
    │   ├── values.yaml
    │   └── templates/
    │       ├── deployment.yaml
    │       ├── service.yaml
    │       └── hpa.yaml
    │
    ├── argocd/
    │   └── application.yaml
    │
    ├── Dockerfile
    ├── .dockerignore
    ├── requirements.txt
    ├── requirements-dev.txt
    ├── .gitignore
    └── README.md
    You can add Terraform files for EKS, networking, ECR, IAM roles, and the GitHub OIDC provider as the next infrastructure milestone.
18. Resume project description
    Once you have actually completed and tested the implementation, add this project to your DevOps resume.
    Production-Grade Python CI/CD Automation on AWS EKS
    Technologies: Python, FastAPI, GitHub Actions, Docker, AWS ECR, AWS EKS, Terraform, Kubernetes, Helm, ArgoCD, Prometheus, Grafana, Trivy, AWS IAM OIDC.
- Developed a containerized Python FastAPI application with automated unit testing using Pytest.
- Implemented GitHub Actions CI/CD pipelines for code quality, automated testing, dependency vulnerability scanning, and Docker image builds.
- Integrated GitHub Actions with AWS IAM using OIDC federation and temporary credentials, eliminating long-lived AWS access keys.
- Automated Docker image publishing to Amazon ECR using immutable Git commit SHA tags.
- Provisioned AWS cloud infrastructure using Terraform and deployed containerized applications on Amazon EKS.
- Implemented Kubernetes deployments with Helm, rolling updates, readiness/liveness probes, and horizontal pod autoscaling.
- Integrated ArgoCD GitOps for automated Kubernetes deployment synchronization and version-controlled rollbacks.
- Implemented infrastructure and application monitoring using Prometheus and Grafana, with security scanning using Trivy.
  Don't add performance percentages or claim production traffic until you have measured them.
19. Interview questions this project prepares you for
    Interview question	What you should understand
    What is CI vs CD?	Build/test vs release/deployment
    Why GitHub Actions?	Workflow automation
    Why Docker?	Consistent application packaging
    Why ECR?	Private container registry
    Why OIDC?	Temporary cloud credentials
    Why EKS?	Managed Kubernetes
    Why Helm?	Reusable deployment configuration
    Why ArgoCD?	GitOps reconciliation
    What is HPA?	Automatic pod scaling
    How do you rollback?	Revert GitOps commit
    How do you scan images?	Trivy
    How do you monitor pods?	Prometheus/Grafana
20. Your practical implementation schedule
    I recommend completing the project in seven working sessions.
    Seven-session learning plan
    Hands-on
    1
    Day 1: Python application

FastAPI, Pytest, local execution
2
Day 2: Docker

Dockerfile, image building, container testing
3
Day 3: GitHub Actions

CI, linting, testing, security checks
4
Day 4: AWS ECR + OIDC

IAM, AWS authentication, image publishing
5
Day 5: Terraform + EKS

Infrastructure, Kubernetes, Helm
6
Day 6: ArgoCD + GitOps

Automatic deployment, release and rollback
7
Day 7: Monitoring + interview

Prometheus, Grafana, security, documentation
Cost control: EKS, NAT gateways, EC2 worker nodes, load balancers, and monitoring infrastructure can incur AWS charges. Destroy practice infrastructure when finished and retain Terraform state securely.
21. Let's start building it together
    I recommend we implement this in your actual Mac environment, rather than just reading code.

Since you have already practiced Python, AWS, Terraform, and EKS, we'll use AWS us-west-2 and build the project incrementally. First, verify that your AWS account and Kubernetes cluster are healthy before provisioning anything new.
Project setup

1. Development environment
   MacBook / macOS
   Linux / Ubuntu
   Windows
2. Deployment target
   AWS EKS (recommended)
   AWS ECS Fargate
   Docker on EC2
3. Current experience
   Start from scratch, explain every command
   I know Docker and AWS; focus on CI/CD
   Production implementation and advanced DevOps
   Start Phase 1
   My goal is to help you finish with a working GitHub repository that you can demonstrate in a Cloud DevOps Engineer interview.

As this conversation gets longer, ChatGPT may lose track of details from earlier in the chat. Upgrade for more context in every conversation.