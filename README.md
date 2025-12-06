# README.md

# Embeddings App with FastAPI and PostgreSQL pgvector

A simple Docker-based application for storing text embeddings in PostgreSQL with pgvector and performing similarity search with 3D visualization.

## Features

- 📝 Store text and automatically generate embeddings
- 🔍 Similarity search with cosine distance
- 📊 Paginated search results
- 📈 3D visualization of embedding space using PCA
- 🐳 Fully containerized with Docker

## Project Structure

```
embeddings-app/
├── docker-compose.yml          # Docker orchestration
├── Dockerfile                  # FastAPI app container
├── requirements.txt            # Python dependencies
├── app/
│   ├── main.py                # FastAPI application
│   ├── database.py            # Database models and config
│   └── embeddings_service.py  # Text-to-embedding conversion
└── README.md
```

## Prerequisites

- Docker Desktop installed on Windows
- At least 4GB RAM available for Docker

## Setup and Run

1. **Clone or create the project directory:**
   ```bash
   cd embeddings-app
   ```

2. **Build and start containers:**
   ```bash
   docker-compose up --build
   ```

   This will:
   - Pull PostgreSQL with pgvector extension
   - Build the FastAPI application
   - Start both services
   - Initialize the database

3. **Access the application:**
   - Open browser: http://localhost:8000
   - API docs: http://localhost:8000/docs

## Usage

### 1. Add Text
- Go to "Add Text" tab
- Enter any text and click "Add Embedding"
- Text will be converted to 384-dimensional vector and stored

### 2. Search Similar Text
- Go to "Search" tab
- Enter search query
- Adjust results per page and page number
- Click "Search" to find similar texts

### 3. Visualize Embeddings
- Go to "3D Visualization" tab
- Click "Load Visualization"
- Interactive 3D plot shows embeddings reduced to 3 dimensions
- Hover over points to see text snippets

## API Endpoints

- `POST /embed` - Add text and create embedding
- `POST /search` - Search for similar texts
- `GET /visualize` - Get 3D coordinates for all embeddings
- `GET /stats` - Get total count of embeddings
- `DELETE /clear` - Clear all embeddings

## Technology Stack

- **FastAPI**: Modern Python web framework
- **PostgreSQL**: Database with pgvector extension
- **pgvector**: Vector similarity search
- **sentence-transformers**: Text embedding model (all-MiniLM-L6-v2)
- **scikit-learn**: PCA for dimensionality reduction
- **Plotly**: 3D visualization
- **Docker**: Containerization

## Stopping the Application

```bash
docker-compose down
```

To remove volumes (delete all data):
```bash
docker-compose down -v
```

## Notes

- Embeddings are 384-dimensional vectors
- Uses cosine similarity for search
- PCA reduces to 3D for visualization
- Data persists in Docker volume `postgres_data`

## Troubleshooting

**Port already in use:**
- Stop other services on ports 8000 or 5432
- Or modify ports in `docker-compose.yml`

**Container won't start:**
- Check Docker Desktop is running
- Ensure enough disk space and RAM
- Check logs: `docker-compose logs`

**Database connection errors:**
- Wait for database health check to complete
- Check logs: `docker-compose logs db`
