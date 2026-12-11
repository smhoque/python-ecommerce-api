# Python E-Commerce API

This repository is a hands-on DevOps portfolio project for learning how to build, test, containerize, and deploy a Python API. The application is a FastAPI service with an in-memory product catalog.

The project includes the FastAPI application, automated tests, Docker configuration, GitHub Actions CI and ECR publishing, Terraform for ECR and GitHub OIDC, and a Helm chart for Kubernetes.

## Learning Objectives

By completing this project, you will practice:

- Building REST endpoints with FastAPI and Pydantic
- Testing APIs with pytest and FastAPI's TestClient
- Running Python lint and security checks
- Building and testing Docker containers
- Configuring GitHub Actions CI
- Publishing images to Amazon ECR with GitHub OIDC
- Provisioning AWS infrastructure with Terraform
- Deploying applications to Amazon EKS with Helm
- Implementing health checks, monitoring, rollback, and security controls

## Application Overview

The API is stateless and stores three products in memory:

| ID | Product | Price |
|---:|---|---:|
| 1 | Laptop | 1200 |
| 2 | Keyboard | 80 |
| 3 | Monitor | 350 |

All application state is temporary. Restarting the service restores the original product list.

### Available Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | Return application status |
| `GET` | `/health` | Confirm that the application is healthy |
| `GET` | `/api/products` | List all products |
| `GET` | `/api/products/{id}` | Return one product |
| `GET` | `/docs` | Open Swagger UI |
| `GET` | `/redoc` | Open ReDoc |

Example response:

```bash
curl http://localhost:8000/api/products/1
```

```json
{
  "id": 1,
  "name": "Laptop",
  "price": 1200
}
```

Missing products return HTTP `404`.

## Repository Structure

```text
python-ecommerce-api/
├── app/
│   ├── __init__.py
│   └── main.py
├── tests/
│   └── test_main.py
├── .github/workflows/
│   ├── ci.yml
│   └── cd.yml
├── terraform/
├── helm/
│   ├── Chart.yaml
│   ├── values.yaml
│   └── templates/
├── Dockerfile
├── .dockerignore
├── requirements.txt
└── requirements-dev.txt
```

Current implementation status:

| Component | Status |
|---|---|
| FastAPI application | Implemented |
| Unit tests | Implemented |
| Dockerfile | Implemented |
| GitHub Actions CI | Implemented |
| CD workflow | Publishes to ECR and updates the GitOps repository |
| Terraform configuration | Implemented for ECR and GitHub OIDC |
| Helm chart | Implemented |

## Technology Stack

| Category | Technology |
|---|---|
| Application | Python 3.12 and FastAPI |
| Data validation | Pydantic |
| Testing | pytest and HTTPX |
| Code quality | Ruff |
| Security scanning | Bandit and pip-audit |
| Containerization | Docker |
| CI | GitHub Actions |
| Container registry | Amazon ECR |
| Infrastructure | Terraform |
| Kubernetes | Amazon EKS |
| Deployment | Helm |

# Part 1: Run the API Locally

Follow these steps to start the API on your computer. You do not need AWS, Docker, or Kubernetes to run the local version.

### What you need

- Python 3.12
- A terminal (Terminal on macOS, PowerShell on Windows)
- An internet connection for installing Python packages

### Step 1: Open the project directory

If you have not cloned the repository yet, clone it and move into the project:

```bash
git clone <repository-url>
cd python-ecommerce-api
```

Replace `<repository-url>` with the clone URL from your GitHub repository. If you already have the project open in your IDE, open a terminal with the project root as its working directory.

Confirm you are in the correct directory. It should contain `app/`, `tests/`, and `requirements.txt`:

```bash
ls
```

### Step 2: Create a virtual environment

The virtual environment keeps this project's Python packages separate from other projects.

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

After activation, your terminal prompt normally shows `(.venv)`.

### Step 3: Install the project packages

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

The development requirements include the application packages and the tools used for tests and checks.

### Step 4: Start the web server

Run this command from the project root, with the virtual environment activated:

```bash
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Leave this terminal open while using the API. `--reload` restarts the server when you edit application code.

### Step 5: Open and try the API

Open these URLs in your browser:

- API status: http://127.0.0.1:8000/
- Health check: http://127.0.0.1:8000/health
- Interactive API page: http://127.0.0.1:8000/docs
- Alternative API page: http://127.0.0.1:8000/redoc

Or send requests from a second terminal:

```bash
curl http://127.0.0.1:8000/
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/api/products
curl http://127.0.0.1:8000/api/products/1
curl -i http://127.0.0.1:8000/api/products/999
```

The last request returns `404` because product `999` does not exist.

### Step 6: Stop the server

Focus the terminal running Uvicorn and press **Ctrl+C**.

### Run the API from PyCharm

1. Open the repository folder in PyCharm.
2. Open **Settings/Preferences → Project → Python Interpreter** and select the project's `.venv` interpreter. Create `.venv` using the commands above if it does not exist.
3. Open **Run → Edit Configurations…** and add a **Python** configuration.
4. Set **Module name** to `uvicorn`.
5. Set **Parameters** to `app.main:app --reload --host 127.0.0.1 --port 8000`.
6. Set **Working directory** to the repository root.
7. Select the `.venv` interpreter, save, and click **Run**.
8. Open http://127.0.0.1:8000/docs to try the endpoints.

If you use the **Services** tool window, add or run this same Python configuration there. The Services window organizes run configurations; the Python configuration starts the API.

### Troubleshooting local startup

- **`No module named uvicorn`**: activate `.venv` and run `python -m pip install -r requirements-dev.txt`.
- **`Address already in use`**: stop the other server using port `8000`, or change `--port 8000` to another port and use that port in the browser URL.
- **`Could not import module "app.main"`**: check that your terminal's current directory is the repository root and that `app/main.py` exists.
- **Browser cannot connect**: keep the Uvicorn terminal running and check that it reports startup complete.

## Practice an API change

Add a product or change an existing product in `app/main.py`, then restart the server and request the endpoint again.

Suggested exercises:

1. Change the Laptop name.
2. Add a new product to the in-memory list.
3. Change a product validation rule.
4. Add a new endpoint, for example `GET /api/products/count`.

After each change, restart or reload the server and verify the result.

# Part 2: Add and Run Tests

## 4. Run the test suite

```bash
pytest -v
```

The suite should report five passing tests:

- Application status
- Health endpoint
- Product list
- Product lookup
- Missing product response

Generate a CI-style JUnit report:

```bash
pytest -v --junitxml=report.xml
```

## 5. Practice test-driven development

Before changing the API:

1. Add a test for the desired behavior.
2. Run pytest and confirm that the test fails.
3. Update `app/main.py`.
4. Run pytest again and confirm all tests pass.

Example test for a new endpoint:

```python
def test_product_count():
    response = client.get("/api/products/count")

    assert response.status_code == 200
    assert response.json()["count"] == 3
```

# Part 3: Run Quality and Security Checks

## 6. Check Python style

```bash
ruff check app tests
```

To automatically fix supported lint issues:

```bash
ruff check app tests --fix
```

## 7. Scan application code

```bash
bandit -r app
```

A Bandit report does not normally prove that an application is secure. Use the output to investigate and fix risky patterns.

## 8. Scan Python dependencies

```bash
pip-audit -r requirements.txt
```

Practice:

1. Record the vulnerability name and affected package.
2. Identify the recommended fixed version.
3. Update the dependency.
4. Re-run tests and pip-audit.
5. Commit the dependency update separately.

# Part 4: Build and Run Docker

## 9. Build the image

```bash
docker build -t python-ecommerce-api:local .
```

Inspect the image:

```bash
docker image inspect python-ecommerce-api:local
docker image ls python-ecommerce-api
```

## 10. Run and verify the container

```bash
docker run --rm -d \
  --name ecommerce-api \
  -p 8000:8000 \
  python-ecommerce-api:local
```

Wait briefly, then run:

```bash
curl -fsS http://localhost:8000/health
curl -fsS http://localhost:8000/api/products
docker logs ecommerce-api
docker stats ecommerce-api --no-stream
```

Stop the container:

```bash
docker rm -f ecommerce-api
```

## 11. Practice container troubleshooting

Try these exercises:

1. Start the container with the wrong host port and diagnose the error.
2. Stop the container and verify that `/health` is no longer available.
3. Run the container interactively with a shell:

   ```bash
   docker run --rm -it --entrypoint sh python-ecommerce-api:local
   ```

4. Add a Docker health check and verify it with `docker inspect`.
5. Compare container build output after changing `app/main.py`.

# Part 5: Configure GitHub Actions

## 12. Push the project

The CI workflow runs for pull requests and pushes to the `master` branch. It also supports manual workflow dispatch.

```bash
git init
git add .
git commit -m "Initial Python E-Commerce API"
git branch -M master
git remote add origin <repository-url>
git push -u origin master
```

Open the GitHub repository and select **Actions**.

## 13. Understand the CI workflow

`.github/workflows/ci.yml` contains four jobs:

| Job | What it validates |
|---|---|
| `lint` | Python formatting and lint rules |
| `test` | Application behavior and unit tests |
| `dependency-security` | Application code and dependencies |
| `docker-build` | Docker build and API startup |

The Docker job depends on the lint, test, and security jobs. A failure in an earlier job prevents the image build job from running.

## 14. Test CI with pull requests

1. Create a branch:

   ```bash
   git switch -c practice/api-change
   ```

2. Change one endpoint or add a product.
3. Add or update a test.
4. Commit and push:

   ```bash
   git add app tests
   git commit -m "Add API practice change"
   git push -u origin practice/api-change
   ```

5. Open a pull request into `master`.
6. Confirm lint, tests, security checks, and Docker build pass.
7. Merge only after reviewing CI output.

Practice a failure by temporarily changing a test to expect the wrong status code. Confirm that GitHub Actions marks the pull request job as failed, then correct the test.

# Part 6: Prepare AWS Publishing

The CD workflow in `.github/workflows/cd.yml` publishes to ECR after successful CI or through manual workflow dispatch. Do not run AWS publishing until the repository variables and IAM trust policy are configured.

## 15. Create an ECR repository

Install and configure the AWS CLI, then verify access:

```bash
aws sts get-caller-identity
```

Create a repository:

```bash
aws ecr create-repository \
  --repository-name python-ecommerce-api \
  --region us-west-2 \
  --image-tag-mutability IMMUTABLE \
  --image-scanning-configuration scanOnPush=true
```

Record the repository URI from the command output:

```text
<account-id>.dkr.ecr.us-west-2.amazonaws.com/python-ecommerce-api
```

## 16. Configure GitHub OIDC

Create a GitHub OIDC identity provider in AWS IAM:

- Provider URL: `https://token.actions.githubusercontent.com`
- Audience: `sts.amazonaws.com`

Create an IAM role for GitHub Actions with a trust policy restricted to this repository and branch:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Federated": "arn:aws:iam::<account-id>:oidc-provider/token.actions.githubusercontent.com"
      },
      "Action": "sts:AssumeRoleWithWebIdentity",
      "Condition": {
        "StringEquals": {
          "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
          "token.actions.githubusercontent.com:sub": "repo:<github-user>/python-ecommerce-api:ref:refs/heads/master"
        }
      }
    }
  ]
}
```

Verify the actual subject claim used by GitHub Actions before granting trust.

Use a policy that allows only the required ECR operations on the project repository. Do not attach `AdministratorAccess`.

## 17. Add GitHub Actions variables

In **Repository Settings > Secrets and variables > Actions**, add:

| Variable | Example |
|---|---|
| `AWS_ROLE_ARN` | `arn:aws:iam::123456789012:role/GitHubActionsECRRole` |
| `AWS_REGION` | `us-west-2` |
| `ECR_REPOSITORY` | `python-ecommerce-api` |
| `GITOPS_REPOSITORY` | `smhoque/python-ecommerce-gitops` |
| `GITOPS_BRANCH` | `main` (optional; defaults to `main`) |

Also add the `GITOPS_TOKEN` Actions secret. It must be a fine-grained personal
access token with **Contents: read and write** access to the GitOps repository.
Keep the token scoped to that repository; do not store it as a variable.

After a successful CI run, the CD workflow builds, scans, and pushes the image to
ECR using the tested commit SHA as its immutable tag. It then updates
`apps/ecommerce-api/values.yaml` in the GitOps repository with the ECR image
repository and SHA, and pushes a deployment commit. Argo CD watches that
repository and reconciles the change. Set `argocd/application.yaml`'s repository
URL to the GitOps repository before installing the Argo CD Application.

# Part 7: Practice AWS Deployment

## 18. Review the CD workflow

The CD workflow in `.github/workflows/cd.yml`:

1. Runs after successful CI or manual dispatch
2. Requests AWS credentials through OIDC
3. Checks out the exact tested commit
4. Builds and scans the Docker image
5. Publishes the image to ECR with the commit SHA as its tag
6. Updates the GitOps Helm values and pushes a deployment commit

The workflow is limited to successful CI on `master` or an explicit manual
dispatch. Protect the branch and review changes before merging.

## 19. Run infrastructure planning

The Terraform configuration creates:

- An immutable Amazon ECR repository
- ECR image scanning and lifecycle cleanup
- A GitHub Actions OIDC identity provider
- A repository-and-branch restricted IAM role
- A least-privilege ECR publishing policy

Configure AWS credentials locally, then initialize and review the plan:

```bash
terraform fmt -recursive
terraform -chdir=terraform init
terraform -chdir=terraform validate
terraform -chdir=terraform plan
```

Set the GitHub repository and branch variables if they differ from the defaults:

```bash
terraform -chdir=terraform plan \
  -var="github_repository=<github-user>/python-ecommerce-api" \
  -var="github_branch=master"
```

Review every resource, action, and cost before applying:

```bash
terraform -chdir=terraform apply
```

Practice destroying disposable test infrastructure:

```bash
terraform -chdir=terraform destroy
```

Never run destructive infrastructure commands against production.

## 20. Build a Helm deployment

The Helm chart includes a Deployment, ClusterIP Service, optional ServiceAccount,
Horizontal Pod Autoscaler, rolling-update strategy, readiness and liveness probes,
and CPU/memory requests and limits.

Set the ECR image repository and tested commit tag before deployment:

```bash
helm upgrade --install ecommerce-api helm/ \
  --namespace ecommerce \
  --create-namespace \
  --set image.repository="<account-id>.dkr.ecr.us-west-2.amazonaws.com/python-ecommerce-api" \
  --set image.tag="<commit-sha>"
```

Validate the chart:

```bash
helm lint helm/
helm template ecommerce-api helm/
```

Deploy to an existing EKS cluster:

```bash
aws eks update-kubeconfig \
  --region us-west-2 \
  --name <cluster-name>

kubectl get nodes
helm upgrade --install ecommerce-api helm/ \
  --namespace ecommerce \
  --create-namespace
```

# Part 8: Practice Operations

## 21. Verify a deployment

```bash
kubectl get pods -n ecommerce
kubectl get deployments -n ecommerce
kubectl get services -n ecommerce
kubectl rollout status deployment/python-ecommerce-api -n ecommerce
kubectl logs deployment/python-ecommerce-api -n ecommerce --tail=100
```

Port-forward and test the service:

```bash
kubectl port-forward service/python-ecommerce-api 8000:80 -n ecommerce
```

In a second terminal:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/api/products
```

## 22. Practice rollback

For a GitOps deployment, the release workflow commits the tested image to the
GitOps repository automatically. To roll back:

1. Deploy a broken image through the release workflow.
2. Observe a failed health check or pod rollout.
3. Revert the Git change that updated the deployed image.
4. Allow the deployment system to reconcile the previous version.
5. Confirm that `/health` responds successfully.

Prefer Git revert and GitOps reconciliation instead of a permanent manual `kubectl rollout undo`. Argo CD or another controller may otherwise restore the Git-defined version.

## 23. Practice monitoring

Add or install monitoring and collect:

- Pod CPU and memory
- Pod restart count
- HTTP 5xx response rate
- API latency
- Available replicas
- Node CPU and memory

Create alerts for:

- More than one unavailable replica
- Elevated error rate
- Repeated pod restarts
- Sustained high CPU or memory
- Failed readiness checks

## Interview Practice

For each area, prepare a short explanation:

- Why use a virtual environment and requirements files?
- Why run lint and tests before building an image?
- Why run as a non-root Docker user?
- Why use GitHub OIDC instead of AWS access keys?
- What makes an image tag immutable?
- When should an application use RDS instead of in-memory state?
- How do readiness and liveness probes differ?
- Why use Git revert for a GitOps rollback?
- How does CI differ from CD?
- How would you reduce a production deployment's blast radius?

# Production Hardening Checklist

Before a real deployment:

- [ ] Pin application dependencies
- [ ] Pin third-party GitHub Actions by full commit SHA
- [ ] Use least-privilege AWS and Kubernetes permissions
- [ ] Add image vulnerability and secret scanning
- [ ] Sign images and verify signatures
- [ ] Generate and store SBOMs
- [ ] Deploy by image digest when possible
- [ ] Configure network policies
- [ ] Add encryption and database backup procedures
- [ ] Separate development, staging, and production environments
- [ ] Add deployment approvals
- [ ] Add observability and application metrics
- [ ] Test load, failure, rollback, and disaster recovery


This line is for commit purpose