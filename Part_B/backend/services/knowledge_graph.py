"""
Knowledge Graph Service
Manages concept relationships and knowledge representation
"""

import networkx as nx
from typing import Dict, List, Any, Set
from collections import defaultdict


class KnowledgeGraph:
    """Knowledge graph for educational concepts and relationships."""
    
    def __init__(self):
        self.graph = nx.DiGraph()
        self.concept_info = {}
    
    def build_from_content(self, content: List[Dict[str, Any]]):
        """Build knowledge graph from educational content."""
        # Extract all concepts
        all_concepts = set()
        concept_to_resources = defaultdict(list)
        
        for item in content:
            concepts = item.get('concepts', [])
            topic = item.get('topic', '')
            item_id = item.get('id', '')
            
            # Add topic as a concept
            if topic:
                all_concepts.add(topic.lower())
                concept_to_resources[topic.lower()].append(item_id)
            
            # Add concepts
            for concept in concepts:
                concept_lower = concept.lower()
                all_concepts.add(concept_lower)
                concept_to_resources[concept_lower].append(item_id)
                
                # Add relationship: concept -> topic
                if topic:
                    self.graph.add_edge(concept_lower, topic.lower(), 
                                      relationship='belongs_to')
            
            # Add prerequisite relationships
            prerequisites = item.get('prerequisites', [])
            for prereq in prerequisites:
                prereq_lower = prereq.lower()
                all_concepts.add(prereq_lower)
                
                # Add edge: prerequisite -> concept
                for concept in concepts:
                    self.graph.add_edge(prereq_lower, concept.lower(),
                                      relationship='prerequisite')
                
                if topic:
                    self.graph.add_edge(prereq_lower, topic.lower(),
                                      relationship='prerequisite')
        
        # Store concept information
        for concept in all_concepts:
            related_concepts = list(self.graph.successors(concept))
            prerequisite_concepts = [
                node for node in self.graph.predecessors(concept)
                if self.graph[node][concept].get('relationship') == 'prerequisite'
            ]
            
            self.concept_info[concept] = {
                'concept': concept,
                'resources': concept_to_resources.get(concept, []),
                'related_concepts': related_concepts,
                'prerequisites': prerequisite_concepts,
                'degree': self.graph.degree(concept)
            }
    
    def get_concept_info(self, concept: str) -> Dict[str, Any]:
        """Get information about a concept."""
        return self.concept_info.get(concept.lower())
    
    def find_related_concepts(self, concept: str, max_depth: int = 2) -> List[str]:
        """Find related concepts using graph traversal."""
        if concept.lower() not in self.graph:
            return []
        
        related = set()
        visited = set()
        
        def dfs(node, depth):
            if depth > max_depth or node in visited:
                return
            visited.add(node)
            related.add(node)
            
            for neighbor in self.graph.successors(node):
                dfs(neighbor, depth + 1)
            for neighbor in self.graph.predecessors(node):
                dfs(neighbor, depth + 1)
        
        dfs(concept.lower(), 0)
        related.discard(concept.lower())  # Remove the concept itself
        return list(related)
    
    def get_learning_path(self, start_concept: str, target_concept: str) -> List[str]:
        """Find learning path from start to target concept."""
        try:
            path = nx.shortest_path(self.graph, start_concept.lower(), target_concept.lower())
            return path
        except nx.NetworkXNoPath:
            return []

