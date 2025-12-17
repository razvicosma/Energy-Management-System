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
-   **Infrastructure**: Docker, Docker Compose, Traefik
-   **Messaging**: RabbitMQ
-   **Database**: PostgreSQL
-   **AI/ML**: Ollama (LLM)

## Build and Run Instructions

1.  **Prerequisites**:
    -   Docker and Docker Compose installed.
    -   Create a `.env` file in the root directory (see `.env.example` or documentation).

2.  **Start the System**:
    ```bash
    docker-compose up --build -d
    ```
    This will start all services, including the simulators and the AI engine.

3.  **Access Components**:
    -   **Frontend**: http://localhost
    -   **Traefik Dashboard**: http://localhost:8888
    -   **RabbitMQ Console**: http://localhost:15672

## Architecture Overview

1.  **Data Ingestion**: Simulators push data -> RabbitMQ (`device_data_queue`) -> Load Balancer -> Monitoring Queues -> Monitoring Services -> Database.
2.  **User Sync**: User Service (Create User) -> RabbitMQ event -> Device Service (Sync owner).
3.  **Chat Flow**: Client (WebSocket) -> Chat Service -> (Optional: AI Service -> Ollama) -> Response.

## Disclaimer
This project is for educational purposes as part of the Distributed Systems course.
