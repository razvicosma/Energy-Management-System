# Distributed Systems - Assignment 3: Asynchronous Communication

This project extends the existing distributed system (from Assignment 2) with new microservices and asynchronous communication capabilities using RabbitMQ. It introduces a Device Data Simulator, a Monitoring Microservice, and implements event-based synchronization for user and device data.

## Project Structure

The project consists of several microservices, a frontend application, and infrastructure components managed by Docker Compose:

- **`traefik`**: API Gateway and reverse proxy.
- **`auth-microservice`**: Handles user authentication and authorization.
- **`user-microservice`**: Manages user data.
- **`device-microservice`**: Manages device data, now includes synchronization logic for known users.
- **`monitoring-microservice`**: **ADDED** Consumes device data, computes hourly consumption, and stores it.
- **`simulator`**: **ADDED** A standalone application that simulates smart meter readings and publishes them to RabbitMQ.
- **`frontend`**: React-based web application for user interaction, now includes a view for device consumption.
- **`rabbitmq`**: **ADDED** Message broker for asynchronous communication and event-based synchronization.
- **`*-db`**: PostgreSQL databases for `auth`, `user`, `device`, and `monitoring` microservices.

## New Features Implemented

1.  **Device Data Simulator**: Generates simulated energy consumption data for devices and publishes it to RabbitMQ.
2.  **Monitoring Microservice**: Subscribes to device data, aggregates it into hourly consumption records, and stores them in a dedicated database.
3.  **Event-Based Synchronization**:
    *   **User Synchronization**: When a new user is created in the `user-microservice`, an event is published to RabbitMQ. The `device-microservice` consumes this event to maintain a local list of "known users" to enforce referential integrity for `owner_id` on devices.
4.  **Frontend Integration**: The frontend now includes a feature to view historical hourly energy consumption for individual devices, displayed via an interactive chart.

## Technologies Used

-   **Backend**: Python (FastAPI, SQLAlchemy, Pika)
-   **Frontend**: React, Material-UI, react-chartjs-2
-   **Database**: PostgreSQL
-   **Message Broker**: RabbitMQ
-   **API Gateway**: Traefik
-   **Containerization**: Docker, Docker Compose

## Build and Run Instructions

1.  **Prerequisites**:
    *   Docker and Docker Compose installed.
    *   `.env` file containing the following
    *       #JWT secret

            JWT_SECRET=your_jwt_secret_here

            #Database URLs

            USER_DATABASE_URL=postgresql://postgres:your_password@user-db:5432/user_service

            DEVICE_DATABASE_URL=postgresql://postgres:your_password@device-db:5432/device_service

            AUTH_DATABASE_URL=postgresql://postgres:your_password@auth-db:5432/auth
            MONITORING_DATABASE_URL=postgresql://postgres:your_password@monitoring-db:5432/monitoring_service

            # Shared PostgreSQL Credentials

            POSTGRES_USER=postgres
            POSTGRES_PASSWORD=your_postgres_password

            # RabbitMQ

            RABBITMQ_HOST=rabbitmq
            RABBITMQ_PORT=5672
            RABBITMQ_DEFAULT_USER=your_rabbitmq_user
            RABBITMQ_DEFAULT_PASS=your_rabbitmq_password

            # Device Microservice

            DEVICE_ID=your_device_uuid_here

2.  **Navigate to the `distributed` directory**:
    ```bash
    cd /mnt/e/Facultate/distributed/distributed
    ```

3.  **Build and Start the services**:
    ```bash
    docker-compose up --build -d
    ```
    This command will:
    *   Build Docker images for all microservices, simulator, and frontend.
    *   Start all containers, including Traefik, RabbitMQ, PostgreSQL databases, microservices, and the frontend.

4.  **Access the Application**:
    *   The frontend will be accessible via Traefik at `http://localhost`.
    *   Traefik Dashboard: `http://localhost:8888`
    *   RabbitMQ Management UI: `http://localhost:15672` (default guest/guest, or user/password as configured in `docker-compose.yml`)

## Usage

### 1. User Management (via Frontend)

*   Access the frontend at `http://localhost`.
*   Register a new user through the login/registration page. This will trigger a `user_created` event to RabbitMQ, and the `device-microservice` will record the user as a "known user".

### 2. Device Management (via Frontend)

*   Log in with an existing user.
*   Navigate to the `/home` (My Devices) page.
*   You can create new devices. Ensure the `owner_id` (implicitly linked to the logged-in user) is valid.

### 3. Device Data Simulator

*   The `simulator` container starts automatically with `docker-compose up`.
*   It will continuously generate simulated energy consumption data for a random device ID and publish it to the `device_data_queue` in RabbitMQ every 10 seconds (for demonstration).

### 4. Viewing Energy Consumption Data (via Frontend)

*   From the `/home` (My Devices) page, click on the "View Consumption" button next to any device.
*   This will navigate to `/consumption/<device_id>`, where you can select a date and view the hourly energy consumption data for that device on the chosen day. The data is fetched from the `monitoring-microservice` and displayed using `Chart.js`.

### 5. Monitoring Microservice

*   The `monitoring-microservice` container starts automatically.
*   It consumes messages from the `device_data_queue`, processes them, aggregates hourly values, and stores them in its `monitoring-db` PostgreSQL database.

## Deployment Diagram (Conceptual)

The system is deployed using Docker Compose, orchestrating multiple containers on a single host.

-   **Clients (Frontend)**: Users interact with the React frontend in their web browsers.
-   **API Gateway (`traefik`)**: All external HTTP requests are routed through Traefik. It acts as a reverse proxy, handling routing, load balancing, and SSL termination (not configured in this setup). It routes requests to the appropriate microservices based on paths (e.g., `/auth`, `/users`, `/devices`, `/monitoring`). Traefik also includes a JWT validation middleware to secure API endpoints.
-   **Microservices**:
    -   `auth-microservice`: Provides authentication and authorization services.
    -   `user-microservice`: Manages user profiles. When a user is created, it publishes a `user_created` event to RabbitMQ.
    -   `device-microservice`: Manages registered devices. It consumes `user_created` events from RabbitMQ to keep a local cache of known user IDs. It also serves device-related API requests.
    -   `monitoring-microservice`: Consumes raw device measurement data from RabbitMQ, processes it into hourly consumption, and stores it. It also exposes an API for fetching aggregated consumption data.
-   **Databases**: Each microservice (`auth`, `user`, `device`, `monitoring`) has its own dedicated PostgreSQL database instance (`auth-db`, `user-db`, `device-db`, `monitoring-db`) for data persistence.
-   **Message Broker (`rabbitmq`)**: Central hub for asynchronous communication.
    -   **Data Collection Channel**: The `simulator` publishes raw device measurement data to a queue (e.g., `device_data_queue`), which the `monitoring-microservice` consumes.
    -   **Synchronization Channel**: The `user-microservice` publishes `user_created` events to a separate exchange/queue (e.g., `synchronization_exchange`/`synchronization_queue`), which the `device-microservice` subscribes to.
-   **Device Data Simulator (`simulator`)**: A standalone process that pushes simulated data directly to RabbitMQ.

The services communicate with each other over a shared Docker network (`demo_net`), which is managed by Docker Compose.

This setup ensures loose coupling between services, scalability, and resilience through asynchronous messaging.
