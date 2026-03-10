"""
Graph data structures for microchip routing system.
"""

from typing import Dict, List, Set, Optional, Tuple
from dataclasses import dataclass
from collections import defaultdict
import json


@dataclass
class Node:
    """Represents a node in the routing graph."""
    id: str
    x: float
    y: float
    label: str = ""
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "x": self.x,
            "y": self.y,
            "label": self.label
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Node':
        return cls(
            id=data["id"],
            x=data["x"],
            y=data["y"],
            label=data.get("label", "")
        )


@dataclass
class Edge:
    """Represents an edge in the routing graph."""
    source: str
    target: str
    weight: float
    congestion_penalty: float = 0.0
    
    def to_dict(self) -> dict:
        return {
            "source": self.source,
            "target": self.target,
            "weight": self.weight,
            "congestion_penalty": self.congestion_penalty
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Edge':
        return cls(
            source=data["source"],
            target=data["target"],
            weight=data["weight"],
            congestion_penalty=data.get("congestion_penalty", 0.0)
        )


class Graph:
    """Graph data structure for microchip routing."""
    
    def __init__(self):
        self.nodes: Dict[str, Node] = {}
        self.edges: Dict[Tuple[str, str], Edge] = {}
        self.adjacency_list: Dict[str, List[str]] = defaultdict(list)
        self.reverse_adjacency: Dict[str, List[str]] = defaultdict(list)
    
    def add_node(self, node: Node) -> None:
        """Add a node to the graph."""
        self.nodes[node.id] = node
        if node.id not in self.adjacency_list:
            self.adjacency_list[node.id] = []
        if node.id not in self.reverse_adjacency:
            self.reverse_adjacency[node.id] = []
    
    def remove_node(self, node_id: str) -> None:
        """Remove a node and all connected edges."""
        if node_id not in self.nodes:
            return
        
        # Remove all edges connected to this node
        edges_to_remove = []
        for (src, tgt), edge in self.edges.items():
            if src == node_id or tgt == node_id:
                edges_to_remove.append((src, tgt))
        
        for edge_key in edges_to_remove:
            self.remove_edge(edge_key[0], edge_key[1])
        
        del self.nodes[node_id]
        if node_id in self.adjacency_list:
            del self.adjacency_list[node_id]
        if node_id in self.reverse_adjacency:
            del self.reverse_adjacency[node_id]
    
    def add_edge(self, edge: Edge) -> None:
        """Add an edge to the graph."""
        key = (edge.source, edge.target)
        self.edges[key] = edge
        
        if edge.target not in self.adjacency_list[edge.source]:
            self.adjacency_list[edge.source].append(edge.target)
        if edge.source not in self.reverse_adjacency[edge.target]:
            self.reverse_adjacency[edge.target].append(edge.source)
    
    def remove_edge(self, source: str, target: str) -> None:
        """Remove an edge from the graph."""
        key = (source, target)
        if key in self.edges:
            del self.edges[key]
        
        if target in self.adjacency_list[source]:
            self.adjacency_list[source].remove(target)
        if source in self.reverse_adjacency[target]:
            self.reverse_adjacency[target].remove(source)
    
    def get_edge(self, source: str, target: str) -> Optional[Edge]:
        """Get an edge between two nodes."""
        return self.edges.get((source, target))
    
    def get_neighbors(self, node_id: str) -> List[str]:
        """Get all neighbors of a node."""
        return self.adjacency_list.get(node_id, [])
    
    def get_edge_weight(self, source: str, target: str) -> float:
        """Get the total weight (including congestion penalty) of an edge."""
        edge = self.get_edge(source, target)
        if edge:
            return edge.weight + edge.congestion_penalty
        return float('inf')
    
    def update_edge_weight(self, source: str, target: str, weight: float) -> None:
        """Update the weight of an edge."""
        edge = self.get_edge(source, target)
        if edge:
            edge.weight = weight
    
    def update_congestion_penalty(self, source: str, target: str, penalty: float) -> None:
        """Update the congestion penalty of an edge."""
        edge = self.get_edge(source, target)
        if edge:
            edge.congestion_penalty = penalty
    
    def get_subgraph(self, node_ids: Set[str]) -> 'Graph':
        """Create a subgraph containing only specified nodes and their edges."""
        subgraph = Graph()
        for node_id in node_ids:
            if node_id in self.nodes:
                subgraph.add_node(self.nodes[node_id])
        
        for (src, tgt), edge in self.edges.items():
            if src in node_ids and tgt in node_ids:
                subgraph.add_edge(edge)
        
        return subgraph
    
    def to_dict(self) -> dict:
        """Export graph to dictionary."""
        return {
            "nodes": [node.to_dict() for node in self.nodes.values()],
            "edges": [edge.to_dict() for edge in self.edges.values()]
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Graph':
        """Import graph from dictionary."""
        graph = cls()
        for node_data in data.get("nodes", []):
            graph.add_node(Node.from_dict(node_data))
        for edge_data in data.get("edges", []):
            graph.add_edge(Edge.from_dict(edge_data))
        return graph
    
    def to_json(self, filepath: str) -> None:
        """Export graph to JSON file."""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)
    
    @classmethod
    def from_json(cls, filepath: str) -> 'Graph':
        """Import graph from JSON file."""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return cls.from_dict(data)

