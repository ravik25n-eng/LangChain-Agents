# Deployment & Production Guide

## 🌐 Deployment Architectures

### 1. Local Development (Current Setup)

```
Your Windows PC
├── Python Agent
├── Ollama (LLM)
├── PostgreSQL (local or remote)
└── Logs
```

**Pros**: Full control, no cloud costs
**Cons**: Requires PC always on

---

## ☁️ AWS Deployment (For Production)

### Architecture Option 1: ECS Fargate (Recommended)

```
AWS CloudFormation / IaC
    ↓
    ├── ECR (Docker Image Registry)
    │   └── error-agent:latest
    │
    ├── ECS Fargate Cluster
    │   └── error-agent Task
    │       ├── Mount logs to EFS
    │       └── Environment from Secrets Manager
    │
    ├── RDS PostgreSQL
    │   ├── Automated backups
    │   ├── Read replicas
    │   └── Enhanced monitoring
    │
    ├── CloudWatch
    │   ├── Logs (/ecs/error-agent)
    │   ├── Metrics
    │   └── Alarms
    │
    └── Secrets Manager
        ├── DB credentials
        ├── Ollama endpoint
        └── Agent config
```

### Architecture Option 2: Lambda + SQS (Serverless)

```
CloudWatch Events (Schedule)
    ↓
Lambda Trigger (every 5 min)
    ↓
Error-agent Function
    ├── Poll PostgreSQL
    ├── Queue to SQS
    ├── Lambda processes each message
    ├── Call Ollama (via API endpoint)
    └── Write to PostgreSQL

⚠️ Note: Requires Ollama as managed service (e.g., endpoint)
or co-located in VPC with persistent Lambda in same AZ
```

### Architecture Option 3: EC2 + Auto-Scaling

```
Load Balancer
    ↓
Auto-Scaling Group
    ├── Instance 1: error-agent
    ├── Instance 2: error-agent
    └── Instance N: error-agent
    ↓
RDS PostgreSQL (Shared)
    ↓
Ollama Cluster (or managed LLM service)
```

---

## 📋 Pre-Deployment Checklist

### Code Readiness
- [ ] All tests pass locally
- [ ] No hardcoded credentials
- [ ] Logging configured properly
- [ ] Error handling implemented
- [ ] Database migrations tested

### Infrastructure Readiness
- [ ] AWS account created
- [ ] VPC configured
- [ ] RDS PostgreSQL provisioned
- [ ] ECR repository created
- [ ] IAM roles/policies configured

### Configuration Readiness
- [ ] All secrets in Secrets Manager
- [ ] Environment variables documented
- [ ] Database backups tested
- [ ] Monitoring alerts configured

---

## 🐳 Docker Image Build & Push

### Build Docker Image

```powershell
# From project root
docker build -t error-agent:latest -f docker/Dockerfile .

# Verify
docker run --rm error-agent:latest python -m src.main --help
```

### Push to AWS ECR

```powershell
# Authenticate with ECR
aws ecr get-login-password --region us-east-1 | `
  docker login --username AWS --password-stdin 123456789.dkr.ecr.us-east-1.amazonaws.com

# Tag image
docker tag error-agent:latest `
  123456789.dkr.ecr.us-east-1.amazonaws.com/error-agent:latest

# Push
docker push 123456789.dkr.ecr.us-east-1.amazonaws.com/error-agent:latest
```

---

## 🚀 ECS Fargate Deployment (Recommended)

### Step 1: Create ECS Cluster

```powershell
aws ecs create-cluster --cluster-name error-agent-cluster --region us-east-1
```

### Step 2: Create Task Definition

Save as `ecs-task-definition.json`:

```json
{
  "family": "error-agent",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "1024",
  "memory": "2048",
  "containerDefinitions": [
    {
      "name": "error-agent",
      "image": "123456789.dkr.ecr.us-east-1.amazonaws.com/error-agent:latest",
      "essential": true,
      "portMappings": [],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/error-agent",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      },
      "environment": [
        {
          "name": "ENVIRONMENT",
          "value": "production"
        },
        {
          "name": "POLL_INTERVAL",
          "value": "30"
        },
        {
          "name": "LOG_LEVEL",
          "value": "INFO"
        }
      ],
      "secrets": [
        {
          "name": "DB_HOST",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:123456789:secret:error-agent/db-host"
        },
        {
          "name": "DB_PORT",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:123456789:secret:error-agent/db-port"
        },
        {
          "name": "DB_NAME",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:123456789:secret:error-agent/db-name"
        },
        {
          "name": "DB_USER",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:123456789:secret:error-agent/db-user"
        },
        {
          "name": "DB_PASSWORD",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:123456789:secret:error-agent/db-password"
        },
        {
          "name": "LLM_BASE_URL",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:123456789:secret:error-agent/llm-base-url"
        }
      ]
    }
  ],
  "executionRoleArn": "arn:aws:iam::123456789:role/ecsTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::123456789:role/error-agent-task-role"
}
```

### Step 3: Register Task Definition

```powershell
aws ecs register-task-definition --cli-input-json file://ecs-task-definition.json --region us-east-1
```

### Step 4: Create Service

```powershell
aws ecs create-service `
  --cluster error-agent-cluster `
  --service-name error-agent-service `
  --task-definition error-agent:1 `
  --desired-count 1 `
  --launch-type FARGATE `
  --network-configuration "awsvpcConfiguration={subnets=[subnet-12345],securityGroups=[sg-12345]}" `
  --region us-east-1
```

### Step 5: Monitor Service

```powershell
# Check service status
aws ecs describe-services `
  --cluster error-agent-cluster `
  --services error-agent-service `
  --region us-east-1

# View logs
aws logs tail /ecs/error-agent --follow --region us-east-1

# Update service (after new image)
aws ecs update-service `
  --cluster error-agent-cluster `
  --service error-agent-service `
  --task-definition error-agent:2 `
  --force-new-deployment `
  --region us-east-1
```

---

## 🔐 Security Best Practices

### Secrets Management

```powershell
# Store secrets in AWS Secrets Manager
aws secretsmanager create-secret `
  --name error-agent/db-password `
  --secret-string '<password>' `
  --region us-east-1

# Retrieve in code (automatic in ECS)
import boto3
client = boto3.client('secretsmanager')
response = client.get_secret_value(SecretId='error-agent/db-password')
password = response['SecretString']
```

### IAM Permissions

Create `error-agent-task-role.json`:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "secretsmanager:GetSecretValue"
      ],
      "Resource": "arn:aws:secretsmanager:us-east-1:123456789:secret:error-agent/*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "cloudwatch:PutMetricData"
      ],
      "Resource": "*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "ec2:DescribeSecurityGroups"
      ],
      "Resource": "*"
    }
  ]
}
```

### VPC & Network Security

```python
# Ensure PostgreSQL is in private subnet
# Agent runs in private subnet with VPC endpoint to Secrets Manager
# Ollama accessible via private endpoint or co-located in same VPC

# Use RDS Security Group to allow only agent traffic
# Inbound: Port 5432 from agent Security Group
```

### Database Encryption

```python
# Enable in RDS
- Encrypt at rest: KMS key
- Encrypt in transit: SSL/TLS
- Use IAM database auth (if supported)
```

---

## 📊 Monitoring & Alerting

### CloudWatch Metrics

```python
import boto3
from datetime import datetime

cloudwatch = boto3.client('cloudwatch')

def emit_metrics(agent):
    cloudwatch.put_metric_data(
        Namespace='ErrorAgent',
        MetricData=[
            {
                'MetricName': 'ErrorsProcessed',
                'Value': agent.total_errors_processed,
                'Unit': 'Count',
                'Timestamp': datetime.now()
            },
            {
                'MetricName': 'TasksCreated',
                'Value': agent.total_tasks_created,
                'Unit': 'Count',
                'Timestamp': datetime.now()
            },
            {
                'MetricName': 'DuplicatesFound',
                'Value': agent.total_duplicates_found,
                'Unit': 'Count',
                'Timestamp': datetime.now()
            }
        ]
    )
```

### CloudWatch Alarms

```powershell
# Create alarm for no activity
aws cloudwatch put-metric-alarm `
  --alarm-name error-agent-no-activity `
  --alarm-description "Alert if no errors processed in 1 hour" `
  --metric-name ErrorsProcessed `
  --namespace ErrorAgent `
  --statistic Sum `
  --period 3600 `
  --threshold 0 `
  --comparison-operator LessThanOrEqualToThreshold `
  --evaluation-periods 1 `
  --alarm-actions arn:aws:sns:us-east-1:123456789:AlertTopic

# Create alarm for high failure rate
aws cloudwatch put-metric-alarm `
  --alarm-name error-agent-high-failure `
  --alarm-description "Alert if task failure rate > 10%" `
  --metric-name TaskFailures `
  --namespace ErrorAgent `
  --statistic Average `
  --period 300 `
  --threshold 10 `
  --comparison-operator GreaterThanThreshold `
  --evaluation-periods 2
```

---

## 📈 Scaling Strategies

### Auto-Scaling Based on Error Volume

```python
# Monitor error volume
# If errors > 1000/hour: Scale up agents
# If errors < 100/hour: Scale down

# Implementation with Target Tracking
# Target: Average tasks created per minute = 5
# Scale out if exceeding
```

### Database Scaling

```python
# Read-replicas for distributed queries
# Write-throughput on master for data ingestion

# RDS Proxy for connection pooling
# Reduces connection churn from multiple agents
```

---

## 🧪 Pre-Production Testing

### Load Testing

```python
# Simulate high error volume
def generate_test_errors(count=1000):
    for i in range(count):
        db.execute("""
            INSERT INTO logs_lambda 
            (type, err_type, function, file, messages)
            VALUES (%s, %s, %s, %s, %s)
        """, ('ERROR', f'TestError{i%10}', f'func_{i%20}', 
              f'file_{i%5}.py', f'Test message {i}'))

# Monitor:
# - Agent processing rate
# - Database connection pool
# - LLM response times
# - Memory usage
# - Disk I/O
```

### Chaos Engineering

```python
# Test failure scenarios:
# 1. PostgreSQL connection loss
# 2. Ollama service down
# 3. Network latency
# 4. Database transaction failures
# 5. OOM (out of memory)

# Agent should:
# - Retry with exponential backoff
# - Log detailed errors
# - Gracefully degrade
# - Recover automatically
```

---

## 🚨 Production Runbooks

### Issue: Agent Not Processing Errors

```powershell
# 1. Check logs
aws logs tail /ecs/error-agent --follow

# 2. Verify database connectivity
aws rds describe-db-instances --db-instance-identifier logs-db

# 3. Check Ollama service
curl https://ollama-endpoint/api/tags  # or internal endpoint

# 4. Restart service
aws ecs update-service --cluster error-agent-cluster `
  --service error-agent-service --force-new-deployment

# 5. Check task definition
aws ecs describe-task-definition --task-definition error-agent
```

### Issue: Database Performance Degradation

```sql
-- Check slow queries
SELECT * FROM pg_stat_statements 
WHERE mean_exec_time > 1000 
ORDER BY mean_exec_time DESC;

-- Check index usage
SELECT * FROM pg_stat_user_indexes 
WHERE idx_scan = 0;

-- Check connection count
SELECT count(*) FROM pg_stat_activity;

-- Archive old data
DELETE FROM tasks WHERE created_at < CURRENT_DATE - INTERVAL '90 days';
```

### Issue: Memory Leak

```powershell
# Monitor container memory
aws cloudwatch get-metric-statistics `
  --namespace ECS/ContainerInsights `
  --metric-name MemoryUtilized `
  --start-time 2024-01-01T00:00:00Z `
  --end-time 2024-01-02T00:00:00Z `
  --period 3600 `
  --statistics Average

# If memory increases over time:
# 1. Check for unclosed database connections
# 2. Monitor LLM connection pool
# 3. Profile with memory_profiler
# 4. Check for circular references in task objects
```

---

## 📝 Deployment Checklist

- [ ] Code reviewed and tested locally
- [ ] Docker image builds successfully
- [ ] All secrets defined in Secrets Manager
- [ ] IAM roles with minimal permissions
- [ ] VPC and security groups configured
- [ ] RDS database provisioned with backups
- [ ] Ollama service accessible (or alternate LLM)
- [ ] CloudWatch logs configured
- [ ] Alarms set up for critical metrics
- [ ] Load testing completed
- [ ] Runbooks documented
- [ ] On-call escalation path defined
- [ ] Disaster recovery plan in place
- [ ] Documentation updated
- [ ] Stage deployment validated

---

## 🔄 CI/CD Pipeline

### GitHub Actions Example

```yaml
name: Deploy Agent

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.11'
      - run: pip install -r requirements.txt
      - run: python -m pytest tests/
  
  build:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Build Docker image
        run: docker build -t error-agent:${{ github.sha }} .
      - name: Push to ECR
        run: |
          aws ecr get-login-password | docker login --username AWS --password-stdin ${{ secrets.ECR_REGISTRY }}
          docker tag error-agent:${{ github.sha }} ${{ secrets.ECR_REGISTRY }}/error-agent:latest
          docker push ${{ secrets.ECR_REGISTRY }}/error-agent:latest
  
  deploy:
    needs: build
    runs-on: ubuntu-latest
    steps:
      - name: Update ECS service
        run: |
          aws ecs update-service \
            --cluster error-agent-cluster \
            --service error-agent-service \
            --force-new-deployment
```

---

## 📊 Cost Estimation (AWS)

### Monthly Costs (Rough Estimate)

| Service | Config | Cost |
|---------|--------|------|
| ECS Fargate | 1 vCPU, 2GB RAM, always-on | $40 |
| RDS PostgreSQL | db.t3.medium, 100GB storage | $80 |
| CloudWatch Logs | ~1GB/month | $10 |
| Secrets Manager | 1 secret | $0.40 |
| **Total** | | **~$130/month** |

### Cost Optimization

- Use Fargate Spot (70% discount): ~$12/month compute
- Archive logs to S3
- Use RDS Reserved Instances (30% discount)
- Consolidate multiple agents per cluster
- **Optimized Total**: ~$60-80/month

---

**Now you're ready for production! 🚀**
