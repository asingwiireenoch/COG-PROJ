"""
Initialize the cognitive system components
This script creates the necessary models and data structures
"""

import json
import numpy as np
from pathlib import Path
import pickle
from typing import Set

from services.understanding_engine import IntentClassifier, EntityExtractor
from services.knowledge_graph import KnowledgeGraph
from services.semantic_engine import SemanticEngine

# Paths
data_dir = Path(__file__).parent.parent.parent / "data"
models_dir = Path(__file__).parent.parent.parent / "models"
models_dir.mkdir(parents=True, exist_ok=True)

print("Initializing cognitive system components...")

# 1. Load educational content
print("\n1. Loading educational content...")
with open(data_dir / "educational_content.json", 'r', encoding='utf-8') as f:
    educational_content = json.load(f)
print(f"   Loaded {len(educational_content)} educational resources")

# 2. Extract all academic concepts
print("\n2. Extracting academic concepts...")
academic_concepts = set()
for item in educational_content:
    concepts = item.get('concepts', [])
    topic = item.get('topic', '')
    if topic:
        academic_concepts.add(topic.lower())
    for concept in concepts:
        academic_concepts.add(concept.lower())
    # Add prerequisites
    prerequisites = item.get('prerequisites', [])
    for prereq in prerequisites:
        academic_concepts.add(prereq.lower())

print(f"   Found {len(academic_concepts)} unique concepts")

# 3. Initialize and train intent classifier
print("\n3. Training intent classifier...")
intent_classifier = IntentClassifier()
print("   Intent classifier trained")

# 4. Initialize entity extractor
print("\n4. Initializing entity extractor...")
entity_extractor = EntityExtractor(academic_concepts)
print("   Entity extractor ready")

# 5. Generate content embeddings
print("\n5. Generating content embeddings...")
semantic_engine = SemanticEngine()
content_texts = [
    f"{item.get('title', '')} {item.get('description', '')} {item.get('local_relevance', '')}"
    for item in educational_content
]
content_embeddings = semantic_engine.embed_content(content_texts)
print(f"   Generated embeddings: shape {content_embeddings.shape}")

# 6. Build knowledge graph
print("\n6. Building knowledge graph...")
kg = KnowledgeGraph()
kg.build_from_content(educational_content)
print(f"   Knowledge graph: {kg.graph.number_of_nodes()} nodes, {kg.graph.number_of_edges()} edges")

# 7. Save everything
print("\n7. Saving models and data...")
understanding_data = {
    'intent_classifier': intent_classifier,
    'entity_extractor': entity_extractor,
    'content_embeddings': content_embeddings,
    'academic_concepts': academic_concepts
}

with open(models_dir / "understanding_engine.pkl", 'wb') as f:
    pickle.dump(understanding_data, f)
print("   Saved understanding_engine.pkl")

np.save(models_dir / "content_embeddings.npy", content_embeddings)
print("   Saved content_embeddings.npy")

print("\n✅ System initialization complete!")
print(f"   Models saved to: {models_dir}")






















