# Distributed Systems - Energy Management System

This project is a comprehensive distributed system designed for energy management, featuring microservices architecture, asynchronous communication, real-time chat, and AI integration.

## Project Structure

The project relies on a microservices architecture orchestrated by Docker Compose:

- **`traefik`**: API Gateway and reverse proxy, handling routing and JWT validation.
- **`auth-microservice`**: Manages user authentication (Login/Register) and authorization.
- **`user-microservice`**: Handles user profile management (CRUD).
- **`device-microservice`**: Manages smart metering devices and synchronizes with users.
- **`monitoring-microservices`**: **SCALED** Three instances (`monitoring-1`, `monitoring-2`, `monitoring-3`) that process device energy data.
- **`chat-microservice`**: **NEW** Provides real-time chat support between Users and Admins, featuring an AI Assistant.
- **`load_balancer`**: **NEW** Distributes incoming device data across the multiple monitoring instances.
- **`simulator`**: **SCALED** Three simulator instances generating realistic energy consumption data.
- **`ollama`**: **NEW** Local LLM service powering the AI support bot.
- **`frontend`**: React-based web application for Users and Admins.
- **`rabbitmq`**: Message broker for event-driven communication.
- **`*-db`**: Dedicated PostgreSQL databases for each service.

## Key Features

1.  **Microservices Architecture**: Modular services for Auth, Users, Devices, Monitoring, and Chat.
2.  **Asynchronous Communication**: RabbitMQ handles data ingestion and inter-service synchronization.
3.  **Scalable Monitoring**:
    -   Device data is published to a central queue.
    -   A custom **Load Balancer** distributes data via hashing to specific monitoring queues.
    -   Multiple **Monitoring Instances** process data in parallel.
4.  **Real-Time Chat & Support**:
    -   WebSocket-based chat for instant communication.
    -   **AI Assistant**: Automatic responses to common queries using a local LLM (Ollama).
    -   **Admin Dashboard**: Admins can monitor active chats and intervene.
    -   **Broadcasting**: Admins receive real-time alerts for system-wide events.
5.  **Interactive Frontend**:
    -   **User Portal**: Manage devices, view consumption charts, chat with support.
    -   **Admin Portal**: User management, chat oversight, system alerts.

## Technologies Used

-   **Backend**: Python (FastAPI, SQLAlchemy, Pika, WebSockets)
-   **Frontend**: React, Material-UI, Chart.js
-   **Infrastructure**: Docker, Docker Compose, Kubernetes (k3s), Traefik
-   **CI/CD**: GitLab CI/CD, AWS ECR
-   **Cloud**: AWS EC2, k3s
-   **Messaging**: RabbitMQ
-   **Database**: PostgreSQL
-   **AI/ML**: Ollama (LLM)

## Build and Run Instructions

### Option 1: Local Development (Docker Compose)

1.  **Prerequisites**: Docker and Docker Compose installed.
2.  **Create `.env`** file in the root directory.
3.  **Start**:
    ```bash
    docker-compose up --build -d
    ```
4.  **Access**: http://localhost

### Option 2: Cloud Deployment (AWS + Kubernetes)

This project includes a GitLab CI/CD pipeline that automatically deploys to AWS.

**Pipeline Stages:**
1. **Build**: Builds Docker images using docker-compose
2. **Push**: Pushes images to AWS ECR
3. **Deploy**: Deploys to k3s cluster on AWS EC2

## Architecture Overview

1.  **Data Ingestion**: Simulators -> RabbitMQ -> Load Balancer -> Monitoring Services -> Database.
2.  **User Sync**: User Service -> RabbitMQ event -> Device Service.
3.  **Chat Flow**: Client (WebSocket) -> Chat Service -> (Optional: Ollama AI) -> Response.

## Project Links

-   **Frontend**: http://localhost (local) or http://YOUR_EC2_IP (cloud)
-   **Traefik Dashboard**: http://localhost:8888
-   **RabbitMQ Console**: http://localhost:15672

## Disclaimer
This project is for educational purposes as part of the Distributed Systems course.
