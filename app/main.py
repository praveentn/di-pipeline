# app/main.py
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from sklearn.decomposition import PCA
import numpy as np

from database import init_db, get_db, EmbeddingRecord
from embeddings_service import embedding_service

app = FastAPI(title="Embeddings App")

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    init_db()

# Pydantic models
class TextInput(BaseModel):
    text: str

class SearchQuery(BaseModel):
    query: str
    limit: int = 10
    offset: int = 0

class EmbeddingResponse(BaseModel):
    id: int
    text: str
    similarity: Optional[float] = None

class VisualizationPoint(BaseModel):
    id: int
    text: str
    x: float
    y: float
    z: float

# API Endpoints
@app.post("/embed", response_model=dict)
async def create_embedding(input_data: TextInput, db: Session = Depends(get_db)):
    """Store text and its embedding in the database"""
    embedding = embedding_service.create_embedding(input_data.text)
    
    record = EmbeddingRecord(
        text=input_data.text,
        embedding=embedding
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    
    return {"id": record.id, "text": record.text, "message": "Embedding created successfully"}

@app.post("/search", response_model=List[EmbeddingResponse])
async def search_similar(query: SearchQuery, db: Session = Depends(get_db)):
    """Perform similarity search using cosine distance"""
    query_embedding = embedding_service.create_embedding(query.query)
    
    # Using pgvector's cosine distance operator
    results = db.query(
        EmbeddingRecord.id,
        EmbeddingRecord.text,
        EmbeddingRecord.embedding.cosine_distance(query_embedding).label('distance')
    ).order_by('distance').limit(query.limit).offset(query.offset).all()
    
    return [
        EmbeddingResponse(
            id=r.id,
            text=r.text,
            similarity=1 - r.distance  # Convert distance to similarity
        )
        for r in results
    ]

@app.get("/visualize", response_model=List[VisualizationPoint])
async def get_visualization_data(db: Session = Depends(get_db)):
    """Get all embeddings reduced to 3D for visualization"""
    records = db.query(EmbeddingRecord).all()
    
    if len(records) < 2:
        raise HTTPException(status_code=400, detail="Need at least 2 embeddings for visualization")
    
    # Extract embeddings as numpy array
    embeddings = np.array([r.embedding for r in records])
    
    # Reduce to 3D using PCA
    pca = PCA(n_components=3)
    reduced = pca.fit_transform(embeddings)
    
    # Prepare response
    points = []
    for i, record in enumerate(records):
        points.append(VisualizationPoint(
            id=record.id,
            text=record.text[:50] + "..." if len(record.text) > 50 else record.text,
            x=float(reduced[i][0]),
            y=float(reduced[i][1]),
            z=float(reduced[i][2])
        ))
    
    return points

@app.get("/stats")
async def get_stats(db: Session = Depends(get_db)):
    """Get database statistics"""
    count = db.query(EmbeddingRecord).count()
    return {"total_embeddings": count}

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main HTML interface"""
    return """
<!DOCTYPE html>
<html>
<head>
    <title>Embeddings App</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background: white;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        h1 { color: #333; }
        h2 { color: #666; margin-top: 0; }
        textarea, input {
            width: 100%;
            padding: 10px;
            margin: 10px 0;
            border: 1px solid #ddd;
            border-radius: 4px;
            box-sizing: border-box;
        }
        button {
            background-color: #007bff;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            margin-right: 10px;
        }
        button:hover { background-color: #0056b3; }
        .tabs {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
        }
        .tab {
            padding: 10px 20px;
            background-color: #e9ecef;
            border: none;
            border-radius: 4px 4px 0 0;
            cursor: pointer;
        }
        .tab.active { background-color: white; }
        .tab-content { display: none; }
        .tab-content.active { display: block; }
        .result {
            padding: 10px;
            margin: 10px 0;
            background-color: #f8f9fa;
            border-left: 3px solid #007bff;
            border-radius: 4px;
        }
        .similarity { 
            color: #28a745; 
            font-weight: bold;
        }
        #visualization {
            width: 100%;
            height: 600px;
            border: 1px solid #ddd;
            border-radius: 4px;
        }
        .stats {
            font-size: 18px;
            color: #666;
        }
    </style>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
</head>
<body>
    <h1>🔍 Embeddings Application</h1>
    
    <div class="tabs">
        <button class="tab active" onclick="showTab('add')">Add Text</button>
        <button class="tab" onclick="showTab('search')">Search</button>
        <button class="tab" onclick="showTab('visualize')">3D Visualization</button>
    </div>

    <div id="add" class="tab-content active">
        <div class="container">
            <h2>Add Text to Database</h2>
            <textarea id="inputText" rows="4" placeholder="Enter text to embed..."></textarea>
            <button onclick="addText()">Add Embedding</button>
            <div id="addResult"></div>
        </div>
    </div>

    <div id="search" class="tab-content">
        <div class="container">
            <h2>Similarity Search</h2>
            <input type="text" id="searchQuery" placeholder="Enter search query...">
            <div>
                <label>Results per page: </label>
                <input type="number" id="limit" value="10" min="1" max="50" style="width: 100px;">
                <label>Page: </label>
                <input type="number" id="page" value="1" min="1" style="width: 100px;">
            </div>
            <button onclick="search()">Search</button>
            <div id="searchResults"></div>
        </div>
    </div>

    <div id="visualize" class="tab-content">
        <div class="container">
            <h2>3D Embedding Visualization</h2>
            <p class="stats">Total embeddings: <span id="totalEmbeddings">0</span></p>
            <button onclick="loadVisualization()">Load Visualization</button>
            <div id="visualization"></div>
        </div>
    </div>

    <script>
        function showTab(tabName) {
            document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
            document.querySelectorAll('.tab').forEach(el => el.classList.remove('active'));
            document.getElementById(tabName).classList.add('active');
            event.target.classList.add('active');
            
            if (tabName === 'visualize') {
                loadStats();
            }
        }

        async function addText() {
            const text = document.getElementById('inputText').value;
            if (!text) {
                alert('Please enter some text');
                return;
            }

            const response = await fetch('/embed', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text })
            });

            const result = await response.json();
            document.getElementById('addResult').innerHTML = 
                `<div class="result">✅ ${result.message} (ID: ${result.id})</div>`;
            document.getElementById('inputText').value = '';
        }

        async function search() {
            const query = document.getElementById('searchQuery').value;
            const limit = parseInt(document.getElementById('limit').value);
            const page = parseInt(document.getElementById('page').value);
            const offset = (page - 1) * limit;

            if (!query) {
                alert('Please enter a search query');
                return;
            }

            const response = await fetch('/search', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ query, limit, offset })
            });

            const results = await response.json();
            const resultsDiv = document.getElementById('searchResults');
            
            if (results.length === 0) {
                resultsDiv.innerHTML = '<div class="result">No results found</div>';
                return;
            }

            resultsDiv.innerHTML = results.map((r, idx) => `
                <div class="result">
                    <strong>#${offset + idx + 1} (ID: ${r.id})</strong><br>
                    ${r.text}<br>
                    <span class="similarity">Similarity: ${(r.similarity * 100).toFixed(2)}%</span>
                </div>
            `).join('');
        }

        async function loadStats() {
            const response = await fetch('/stats');
            const stats = await response.json();
            document.getElementById('totalEmbeddings').textContent = stats.total_embeddings;
        }

        async function loadVisualization() {
            const response = await fetch('/visualize');
            
            if (!response.ok) {
                alert('Need at least 2 embeddings for visualization');
                return;
            }

            const data = await response.json();

            const trace = {
                x: data.map(p => p.x),
                y: data.map(p => p.y),
                z: data.map(p => p.z),
                mode: 'markers+text',
                type: 'scatter3d',
                text: data.map(p => `ID: ${p.id}`),
                hovertext: data.map(p => p.text),
                marker: {
                    size: 8,
                    color: data.map(p => p.id),
                    colorscale: 'Viridis',
                    showscale: true
                }
            };

            const layout = {
                title: '3D Embedding Space (PCA Reduced)',
                scene: {
                    xaxis: { title: 'PC1' },
                    yaxis: { title: 'PC2' },
                    zaxis: { title: 'PC3' }
                },
                hovermode: 'closest'
            };

            Plotly.newPlot('visualization', [trace], layout);
        }

        // Load stats on page load
        loadStats();
    </script>
</body>
</html>
    """

@app.delete("/clear")
async def clear_all(db: Session = Depends(get_db)):
    """Clear all embeddings from database"""
    db.query(EmbeddingRecord).delete()
    db.commit()
    return {"message": "All embeddings cleared"}
