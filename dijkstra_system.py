"""
Advanced Dijkstra System with optimizations for microchip routing.
"""

import heapq
import threading
from typing import Dict, List, Set, Optional, Tuple, Callable
from collections import defaultdict
from graph_structures import Graph, Node, Edge
import time


class AdvancedDijkstraSystem:
    """
    Advanced Dijkstra routing system with multiple optimizations:
    - Parallel multi-source processing
    - Optimized priority queue
    - Path caching
    - Dynamic graph updates
    - Modular subgraph handling
    - Performance monitoring
    """
    
    def __init__(self, graph: Graph):
        self.graph = graph
        self.path_cache: Dict[Tuple[str, str], Tuple[List[str], float]] = {}
        self.cache_hits = 0
        self.cache_misses = 0
        self.computation_times: List[float] = []
        self.node_visits: List[int] = []
        self.lock = threading.Lock()
        self.use_cache = True
        self.use_parallel = True
        self.use_modular = False
        self.modular_regions: Dict[str, Set[str]] = {}
    
    def dijkstra(self, source: str, target: Optional[str] = None, 
                 heuristic: Optional[Callable[[str], float]] = None) -> Tuple[Dict[str, float], Dict[str, str]]:
        """
        Standard Dijkstra's algorithm with optional A* heuristic.
        
        Returns:
            distances: Dictionary mapping node_id to shortest distance from source
            predecessors: Dictionary mapping node_id to previous node in shortest path
        """
        start_time = time.time()
        distances = {source: 0.0}
        predecessors: Dict[str, str] = {}
        visited: Set[str] = set()
        node_visit_count = 0
        
        # Priority queue: (distance, node_id)
        pq = [(0.0, source)]
        heapq.heapify(pq)
        
        while pq:
            current_dist, current = heapq.heappop(pq)
            
            if current in visited:
                continue
            
            visited.add(current)
            node_visit_count += 1
            
            # Early termination if target is reached
            if target and current == target:
                break
            
            # Explore neighbors
            for neighbor in self.graph.get_neighbors(current):
                if neighbor in visited:
                    continue
                
                edge_weight = self.graph.get_edge_weight(current, neighbor)
                if edge_weight == float('inf'):
                    continue
                
                new_dist = current_dist + edge_weight
                
                # Apply A* heuristic if provided
                if heuristic:
                    new_dist += heuristic(neighbor) - heuristic(current)
                
                if neighbor not in distances or new_dist < distances[neighbor]:
                    distances[neighbor] = new_dist
                    predecessors[neighbor] = current
                    heapq.heappush(pq, (new_dist, neighbor))
        
        computation_time = time.time() - start_time
        with self.lock:
            self.computation_times.append(computation_time)
            self.node_visits.append(node_visit_count)
        
        return distances, predecessors
    
    def get_shortest_path(self, source: str, target: str, 
                         use_cache: bool = True) -> Tuple[List[str], float]:
        """
        Get shortest path from source to target with caching.
        
        Returns:
            path: List of node IDs from source to target
            distance: Total path distance
        """
        # Check cache
        cache_key = (source, target)
        if use_cache and self.use_cache and cache_key in self.path_cache:
            with self.lock:
                self.cache_hits += 1
            return self.path_cache[cache_key]
        
        with self.lock:
            self.cache_misses += 1
        
        # Use modular subgraph if enabled
        if self.use_modular:
            relevant_nodes = self._get_relevant_nodes(source, target)
            subgraph = self.graph.get_subgraph(relevant_nodes)
            if len(subgraph.nodes) < len(self.graph.nodes):
                # Use subgraph for computation
                original_graph = self.graph
                self.graph = subgraph
                distances, predecessors = self.dijkstra(source, target)
                self.graph = original_graph
            else:
                distances, predecessors = self.dijkstra(source, target)
        else:
            distances, predecessors = self.dijkstra(source, target)
        
        # Reconstruct path
        if target not in distances:
            return [], float('inf')
        
        path = []
        current = target
        while current is not None:
            path.append(current)
            current = predecessors.get(current)
            if current == source:
                path.append(source)
                break
        
        path.reverse()
        distance = distances[target]
        
        # Cache result
        if use_cache and self.use_cache:
            self.path_cache[cache_key] = (path, distance)
        
        return path, distance
    
    def _get_relevant_nodes(self, source: str, target: str) -> Set[str]:
        """Get relevant nodes for modular routing (includes source, target, and their regions)."""
        relevant = {source, target}
        
        # Add nodes from modular regions containing source or target
        for region_name, region_nodes in self.modular_regions.items():
            if source in region_nodes or target in region_nodes:
                relevant.update(region_nodes)
        
        return relevant
    
    def multi_source_routing(self, sources: List[str], targets: List[str],
                            parallel: bool = True) -> Dict[Tuple[str, str], Tuple[List[str], float]]:
        """
        Compute shortest paths from multiple sources to multiple targets.
        
        Args:
            sources: List of source node IDs
            targets: List of target node IDs
            parallel: Whether to use parallel processing
        
        Returns:
            Dictionary mapping (source, target) to (path, distance)
        """
        results: Dict[Tuple[str, str], Tuple[List[str], float]] = {}
        
        if parallel and self.use_parallel:
            # Parallel processing
            threads = []
            results_lock = threading.Lock()
            
            def compute_path(src: str, tgt: str):
                path, dist = self.get_shortest_path(src, tgt)
                with results_lock:
                    results[(src, tgt)] = (path, dist)
            
            for source in sources:
                for target in targets:
                    thread = threading.Thread(target=compute_path, args=(source, target))
                    thread.start()
                    threads.append(thread)
            
            for thread in threads:
                thread.join()
        else:
            # Sequential processing
            for source in sources:
                for target in targets:
                    results[(source, target)] = self.get_shortest_path(source, target)
        
        return results
    
    def invalidate_cache(self, node_id: Optional[str] = None) -> None:
        """Invalidate path cache. If node_id provided, invalidate only paths involving that node."""
        if node_id:
            keys_to_remove = [
                key for key in self.path_cache.keys()
                if node_id in key
            ]
            for key in keys_to_remove:
                del self.path_cache[key]
        else:
            self.path_cache.clear()
    
    def update_graph_dynamically(self, edge_updates: List[Tuple[str, str, float]]) -> None:
        """
        Update graph edge weights dynamically and invalidate affected cache entries.
        
        Args:
            edge_updates: List of (source, target, new_weight) tuples
        """
        affected_nodes = set()
        
        for source, target, new_weight in edge_updates:
            self.graph.update_edge_weight(source, target, new_weight)
            affected_nodes.add(source)
            affected_nodes.add(target)
        
        # Invalidate cache for affected nodes
        for node_id in affected_nodes:
            self.invalidate_cache(node_id)
    
    def update_congestion_penalties(self, congestion_map: Dict[Tuple[str, str], float]) -> None:
        """Update congestion penalties for edges and invalidate cache."""
        affected_nodes = set()
        
        for (source, target), penalty in congestion_map.items():
            self.graph.update_congestion_penalty(source, target, penalty)
            affected_nodes.add(source)
            affected_nodes.add(target)
        
        # Invalidate cache for affected nodes
        for node_id in affected_nodes:
            self.invalidate_cache(node_id)
    
    def detect_congestion(self, threshold: float = 0.5) -> List[Tuple[str, str]]:
        """
        Detect congested edges based on usage patterns.
        
        Returns:
            List of (source, target) tuples for congested edges
        """
        # Simple congestion detection: edges with high penalty
        congested = []
        for (src, tgt), edge in self.graph.edges.items():
            if edge.congestion_penalty > threshold:
                congested.append((src, tgt))
        return congested
    
    def automated_reroute(self, source: str, target: str, 
                         congestion_threshold: float = 0.5) -> Tuple[List[str], float]:
        """
        Automatically reroute path avoiding congested edges.
        
        Returns:
            (path, distance) for rerouted path
        """
        # Detect congestion
        congested = self.detect_congestion(congestion_threshold)
        
        # Temporarily increase weights of congested edges
        original_weights = {}
        for src, tgt in congested:
            edge = self.graph.get_edge(src, tgt)
            if edge:
                original_weights[(src, tgt)] = edge.weight
                edge.weight *= 2.0  # Penalize congested edges
        
        # Compute new path
        path, distance = self.get_shortest_path(source, target, use_cache=False)
        
        # Restore original weights
        for (src, tgt), weight in original_weights.items():
            edge = self.graph.get_edge(src, tgt)
            if edge:
                edge.weight = weight
        
        return path, distance
    
    def get_statistics(self) -> dict:
        """Get performance statistics."""
        total_queries = self.cache_hits + self.cache_misses
        cache_hit_rate = self.cache_hits / total_queries if total_queries > 0 else 0.0
        
        avg_computation_time = (
            sum(self.computation_times) / len(self.computation_times)
            if self.computation_times else 0.0
        )
        
        avg_node_visits = (
            sum(self.node_visits) / len(self.node_visits)
            if self.node_visits else 0
        )
        
        return {
            "cache_hits": self.cache_hits,
            "cache_misses": self.cache_misses,
            "cache_hit_rate": cache_hit_rate,
            "avg_computation_time": avg_computation_time,
            "avg_node_visits": avg_node_visits,
            "total_paths_computed": total_queries,
            "cache_size": len(self.path_cache)
        }
    
    def reset_statistics(self) -> None:
        """Reset performance statistics."""
        self.cache_hits = 0
        self.cache_misses = 0
        self.computation_times.clear()
        self.node_visits.clear()

