#!/bin/bash

# ============================================================================
# LuminaLib Docker Orchestration Script
# Supports: dev (with hot-reload) and prod (optimized) environments
# ============================================================================

# --- Configuration ---
PROJECT_NAME="luminalib"
API_CONTAINER="lumina_api"
WEB_CONTAINER="lumina_web"

# --- Helper Functions ---

check_env() {
    if [ ! -f .env ]; then
        echo ".env not found. Creating from .env.example..."
        cp .env.example .env
        echo ".env created. Please edit it with your secrets (HF_TOKEN, etc.)"
        echo ""
        read -p "Continue? (yes/no): " confirm
        if [ "$confirm" != "yes" ]; then
            echo "Aborting."
            exit 0
        fi
    fi
    export $(cat .env | grep -v '^#' | xargs)
}

print_usage() {
    echo "LuminaLib Docker Management"
    echo ""
    echo "Usage: ./run.sh [COMMAND] [OPTIONS]"
    echo ""
    echo "Commands:"
    echo "  dev                 Start development environment (hot-reload enabled)"
    echo "  prod                Start production environment (optimized)"
    echo "  build               Build images without starting containers"
    echo "    --dev             Build development images"
    echo "    --prod            Build production images"
    echo "  test                Run backend unit tests"
    echo "  lint                Run linters (Python/TS)"
    echo "  seed                Seed database with initial data"
    echo "  status              Show container status and health"
    echo "  logs                Show live logs from containers"
    echo "    --api             Show API logs only"
    echo "    --web             Show Web logs only"
    echo "    --db              Show Database logs only"
    echo "  shell               Open shell in a container"
    echo "    --api             Shell in API container"
    echo "    --web             Shell in Web container"
    echo "    --db              Shell in Database container"
    echo "  start               Start all containers"
    echo "  stop                Stop all containers"
    echo "  restart             Restart all containers"
    echo "  clean               Stop and remove all containers/volumes"
    echo ""
    echo "Examples:"
    echo "  ./run.sh dev                  # Start with hot-reload"
    echo "  ./run.sh prod                 # Start production mode"
    echo "  ./run.sh build --dev          # Build dev images only"
    echo "  ./run.sh build --prod         # Build prod images only"
    echo "  ./run.sh test                 # Run backend tests"
    echo "  ./run.sh logs --api           # Show API logs"
    echo "  ./run.sh shell --web          # Open web container shell"
    echo "  ./run.sh start                # Start all containers"
    echo "  ./run.sh restart              # Restart all containers"
    echo "  ./run.sh stop                 # Stop all containers"
    echo ""
}

seed_db() {
    echo "Checking database status..."
    echo "Waiting for API to be ready..."
    sleep 5
    if ! docker exec -it $API_CONTAINER python seed_data.py; then
        echo "Seeding failed!"
        return 1
    fi
    echo "Database seeded successfully."
}

start_dev() {
    echo "Starting DEVELOPMENT environment..."
    echo "Features: Hot-reload enabled, code sync active"
    echo ""
    check_env
    docker compose build \
        --build-arg TARGET=development \
        web api
    if [ $? -ne 0 ]; then
        echo "Build failed!"
        return 1
    fi
    docker compose up
}

start_prod() {
    echo "Starting PRODUCTION environment..."
    echo "Features: Optimized images, background mode, health checks"
    echo ""
    check_env
    docker compose build \
        --build-arg TARGET=production \
        web api
    if [ $? -ne 0 ]; then
        echo "Build failed!"
        return 1
    fi
    docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
    if [ $? -eq 0 ]; then
        echo "Production environment deployed."
        echo "API: http://localhost:8000"
        echo "Web: http://localhost:3000"
        echo ""
        echo "Run ./run.sh status to check container health"
    else
        echo "Deployment failed!"
        return 1
    fi
}

build_images() {
    local target=$1
    check_env
    if [ "$target" == "dev" ]; then
        echo "Building DEVELOPMENT images..."
        docker compose build --build-arg TARGET=development web api
    elif [ "$target" == "prod" ]; then
        echo "Building PRODUCTION images..."
        docker compose build --build-arg TARGET=production web api
    else
        echo "Invalid target: $target"
        echo "Use: ./run.sh build [--dev|--prod]"
        return 1
    fi
}

run_tests() {
    echo "Running backend unit tests..."
    cd backend || exit 1
    python -m pytest tests/ -v
    cd ..
}

run_lint() {
    echo "Running linters..."
    echo "Python:"
    cd backend && python -m pylint src/ --exit-zero 2>/dev/null || echo "  (pylint not installed, skip)"
    cd ..
    echo "TypeScript/Frontend:"
    cd frontend && npm run lint 2>/dev/null || echo "  (npm not installed, skip)"
    cd ..
    echo "Lint check complete."
}

show_status() {
    echo "Container Status"
    echo "---"
    docker compose ps --format "table {{.Name}}\t{{.Status}}\t{{.Health}}"
    echo ""
    echo "Service URLs"
    echo "  API:  http://localhost:8000"
    echo "  Web:  http://localhost:3000"
    echo "  DB:   localhost:5432"
}

show_logs() {
    local service=$1
    if [ "$service" == "api" ]; then
        docker compose logs -f $API_CONTAINER
    elif [ "$service" == "web" ]; then
        docker compose logs -f $WEB_CONTAINER
    elif [ "$service" == "db" ]; then
        docker compose logs -f lumina_db
    else
        docker compose logs -f
    fi
}

open_shell() {
    local service=$1
    if [ "$service" == "api" ]; then
        echo "Opening shell in API container..."
        docker exec -it $API_CONTAINER /bin/bash
    elif [ "$service" == "web" ]; then
        echo "Opening shell in Web container..."
        docker exec -it $WEB_CONTAINER /bin/sh
    elif [ "$service" == "db" ]; then
        echo "Opening PostgreSQL shell..."
        docker exec -it lumina_db psql -U postgres
    else
        echo "Invalid service: $service"
        return 1
    fi
}

start_containers() {
    echo "Starting all containers..."
    docker compose up -d
    echo "All containers started."
    sleep 3
    show_status
}

stop_containers() {
    echo "Stopping all containers..."
    docker compose down
    echo "All containers stopped."
}

clean_all() {
    echo "Cleaning up all containers and volumes..."
    read -p "Are you sure? This will delete all data. (yes/no): " confirm
    if [ "$confirm" == "yes" ]; then
        docker compose down -v
        echo "Cleanup complete."
    else
        echo "Cleanup cancelled."
    fi
}

restart_containers() {
    echo "Restarting all containers..."
    docker compose restart
    echo "Containers restarted."
    sleep 3
    show_status
}

# ============================================================================
# Main Script Logic
# ============================================================================

case "$1" in
    dev)        start_dev ;;
    prod)       start_prod ;;
    build)
        if [ "$2" == "--dev" ]; then
            build_images "dev"
        elif [ "$2" == "--prod" ]; then
            build_images "prod"
        else
            echo "❌ Specify build target: --dev or --prod"
            echo "Usage: ./run.sh build [--dev|--prod]"
            exit 1
        fi
        ;;
    test)       run_tests ;;
    lint)       run_lint ;;
    seed)       seed_db ;;
    status)     show_status ;;
    logs)       show_logs "$2" ;;
    shell)      open_shell "$2" ;;
    start)      start_containers ;;
    stop)       stop_containers ;;
    clean)      clean_all ;;
    restart)    restart_containers ;;
    *)          print_usage; exit 1 ;;
esac
