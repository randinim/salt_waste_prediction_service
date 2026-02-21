# FastAPI Backend

## Development

1. Copy `.env.example` to `.env` and fill in your secrets.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run locally:
   ```bash
   uvicorn app.api.main:app --reload
   ```

## Production (Docker)

1. Build and start with Docker Compose:
   ```bash
   docker-compose up --build
   ```

## Environment Variables
See `.env.example` for all required variables.

## License
MIT

