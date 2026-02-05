# Quick Start Guide

## Using Docker (Easiest)

1. **Start all services**:
   ```bash
   docker-compose up --build
   ```

2. **Wait for services to start** (about 30 seconds):
   - Database will initialize
   - Backend will start on port 8000
   - Frontend will start on port 3000

3. **Access the application**:
   - Open http://localhost:3000 in your browser
   - Navigate to the Import page
   - Copy and paste the contents of `raw_deals.json`
   - Click "Import Deals"

4. **Explore**:
   - Go to Explorer page to browse and filter deals
   - Go to Market Summary page to view analytics

## Troubleshooting

- **Port conflicts**: If ports 3000, 8000, or 5432 are in use, stop those services or modify ports in `docker-compose.yml`
- **Database connection errors**: Wait a few seconds for PostgreSQL to fully start
- **Frontend not loading**: Check that the backend is running at http://localhost:8000/docs

## Stopping the Application

Press `Ctrl+C` in the terminal, then run:
```bash
docker-compose down
```

To also remove the database volume:
```bash
docker-compose down -v
```

