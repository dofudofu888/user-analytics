.PHONY: dev build clean install

# Development - run both frontend and backend
dev:
	@echo "Starting backend..."
	cd backend && uvicorn main:app --reload --port 8000 &
	@echo "Starting frontend..."
	cd frontend && npm run dev

# Install all dependencies
install:
	cd frontend && npm install
	cd backend && pip install -r requirements.txt

# Production build
build:
	cd frontend && npm run build

# Docker
docker-up:
	docker-compose up --build -d

docker-down:
	docker-compose down

# Clean
clean:
	rm -rf frontend/dist frontend/node_modules
