SALVAGER
Industrial Symbiosis Intelligence Platform

We address the coordination failure in industrial waste management. While Karnataka generates 8.2 million tons of industrial waste annually, facilities simultaneously import raw materials that are chemically identical to discarded byproducts. This repository contains the source code for SALVAGER, a system that automates the identification of viable waste-to-resource exchanges using semantic understanding and multi-objective optimization.

Overview
Our system ingests waste descriptions in natural language, extracts chemical and physical properties, and matches them against industrial demand profiles. We implement semantic similarity scoring to recognize functional equivalence between materials, enabling matches that keyword-based search overlooks.

The platform provides economic impact calculations, environmental metrics, and logistics feasibility scores for every potential exchange.

Core Functionality
Semantic Matching Engine
We utilize Sentence Transformers to generate 384-dimensional embeddings for waste streams. This allows the system to match based on material properties rather than terminology.

Multi-Objective Scoring
Each potential match is scored across four independent vectors:

Material Compatibility (30 percent weight)
Logistics Feasibility (25 percent weight)
Economic Value (25 percent weight)
Facility Reliability (20 percent weight)
Network Analysis
We implement graph-based clustering using NetworkX to identify closed-loop symbiosis opportunities involving three or more facilities.

Visualization
The frontend renders material flows using Sankey diagrams, geographic distributions via Leaflet, and network topology using React Flow.

Technical Stack
Backend

Python 3.10+
FastAPI
SQLite
Sentence Transformers
scikit-learn
NetworkX
Frontend

React 18
Vite
Tailwind CSS
D3.js
React Flow
Leaflet
Infrastructure

Vercel (Frontend hosting)
Railway (Backend hosting)
Installation
We structured the repository into separate frontend and backend directories.

Backend Setup

Bash

cd salvager-backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python init_db.py
uvicorn main:app --reload --port 8000
Frontend Setup

Bash

cd salvager-frontend
npm install
npm run dev
The application runs on http://localhost:5173 and connects to the backend at http://localhost:8000.

Data Foundation
All waste types and facility profiles are derived from verified sources:

Karnataka State Pollution Control Board Annual Report 2022-23
Central Pollution Control Board Waste Classification Guidelines
IPCC Emission Factor Database for CO2 calculations
Bureau of Indian Standards for calorific values
The database includes 20 distinct waste categories and 20 pre-loaded industrial facilities representing Karnataka manufacturing sectors.

Architecture
Our matching logic follows a sequential pipeline:

Input Processing: Text description converted to structured properties.
Embedding Generation: Waste profile encoded into vector space.
Similarity Search: Cosine similarity calculated against demand database.
Scoring: Multi-vector algorithm applies weights and constraints.
Ranking: Results sorted by final composite score.
Scope

Included

Functional semantic matching algorithm
Economic impact calculator with verified rates
CO2 savings estimation
Geographic mapping of matches
Network cluster visualization
Aggregate impact dashboard

Excluded

User authentication systems
Payment processing
Real-time logistics integration
Mobile applications
Predictive forecasting models
Performance
During testing, we achieved the following benchmarks:

Semantic embedding generation: Under 2 seconds
Match retrieval for 50 facilities: Under 3 seconds
Cluster analysis: Under 5 seconds
Concurrent user support: 50 users
Limitations
This system operates on verified static data. Production deployment requires real-time data APIs from pollution control boards, legal frameworks for transaction liability, and certified logistics integrations. The economic figures presented are estimates based on industry averages.






