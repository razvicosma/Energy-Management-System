# Energy Management System

A distributed microservices system for smart energy monitoring, featuring real-time device data processing, chat support, and an admin dashboard.

## Services

| Service | Description | Port |
|---------|-------------|------|
| **traefik** | API Gateway, reverse proxy, JWT validation | 80, 8888 |
| **auth-microservice** | Login, registration, JWT tokens | - |
| **user-microservice** | User profile CRUD | - |
| **device-microservice** | Smart meter device management | - |
| **monitoring (x3)** | Processes energy consumption data | - |
| **chat-microservice** | Real-time WebSocket chat | - |
| **load_balancer** | Distributes data to monitoring instances | - |
| **simulator (x3)** | Generates energy consumption data | - |
| **frontend** | React web application | 80 |
| **rabbitmq** | Message broker | 5672, 15672 |
| **PostgreSQL (x4)** | Databases for auth, users, devices, monitoring | 5433-5436 |

## Tech Stack

- **Backend**: Python, FastAPI, SQLAlchemy, Pika
- **Frontend**: React, Material-UI, Chart.js
- **Infrastructure**: Docker, Docker Compose, Traefik
- **CI/CD**: GitLab CI/CD, AWS ECR
- **Cloud**: AWS EC2
- **Messaging**: RabbitMQ
- **Database**: PostgreSQL

## Local Development

1. Create `.env` file:
```env
JWT_SECRET=your_secret
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password
RABBITMQ_DEFAULT_USER=guest
RABBITMQ_DEFAULT_PASS=guest
DEVICE_ID_1=uuid-1
DEVICE_ID_2=uuid-2
DEVICE_ID_3=uuid-3
```

2. Start services:
```bash
docker-compose up --build -d
```

3. Access:
   - Frontend: http://localhost
   - Traefik Dashboard: http://localhost:8888
   - RabbitMQ: http://localhost:15672

## CI/CD Pipeline

The GitLab CI/CD pipeline has two stages:

### 1. Build & Push
- Builds all Docker images
- Pushes to AWS ECR

### 2. Deploy
- Connects to EC2 via SSH
- Stops running containers
- Cleans up old images
- Pulls new images from ECR
- Starts containers with `docker-compose`

### Required GitLab CI/CD Variables

| Variable | Description |
|----------|-------------|
| `DEPLOY_HOST` | EC2 public IP |
| `SSH_PRIVATE_KEY` | Base64-encoded SSH private key |
| `AWS_ACCOUNT_ID` | AWS account ID |
| `AWS_REGION` | AWS region |
| `AWS_ACCESS_KEY_ID` | AWS access key |
| `AWS_SECRET_ACCESS_KEY` | AWS secret key |
| `JWT_SECRET` | JWT signing secret |
| `POSTGRES_USER` | Database username |
| `POSTGRES_PASSWORD` | Database password |
| `RABBITMQ_DEFAULT_USER` | RabbitMQ username |
| `RABBITMQ_DEFAULT_PASS` | RabbitMQ password |
| `DEVICE_ID_1`, `DEVICE_ID_2`, `DEVICE_ID_3` | Simulator device IDs |

## API Endpoints

All endpoints are routed through Traefik:

| Prefix | Service | Auth Required |
|--------|---------|---------------|
| `/auth/*` | auth-microservice | No (login/register) |
| `/users/*` | user-microservice | Yes |
| `/devices/*` | device-microservice | Yes |
| `/monitoring/*` | monitoring-microservice | No |
| `/chat/*` | chat-microservice | No |

## Data Flow

1. **Device Simulation**: Simulators generate energy data → RabbitMQ
2. **Load Balancing**: Load balancer distributes data to monitoring queues
3. **Processing**: Monitoring instances process and store data
4. **Alerts**: Threshold exceeded → WebSocket alert to users
5. **User Sync**: User changes → RabbitMQ → Device service sync

---
