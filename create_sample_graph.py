"""
Utility script to create a sample graph for testing the routing system.
"""

from graph_structures import Graph, Node, Edge
import math

def create_grid_graph(rows: int = 5, cols: int = 5, spacing: float = 100.0) -> Graph:
    """Create a grid graph for testing."""
    graph = Graph()
    
    # Create nodes in a grid
    nodes = {}
    for i in range(rows):
        for j in range(cols):
            node_id = f"node_{i}_{j}"
            x = j * spacing + 100
            y = i * spacing + 100
            node = Node(id=node_id, x=x, y=y, label=f"{i},{j}")
            graph.add_node(node)
            nodes[(i, j)] = node_id
    
    # Create edges (4-connected grid)
    for i in range(rows):
        for j in range(cols):
            current = nodes[(i, j)]
            
            # Right neighbor
            if j < cols - 1:
                right = nodes[(i, j + 1)]
                weight = spacing / 10.0
                graph.add_edge(Edge(source=current, target=right, weight=weight))
            
            # Bottom neighbor
            if i < rows - 1:
                bottom = nodes[(i + 1, j)]
                weight = spacing / 10.0
                graph.add_edge(Edge(source=current, target=bottom, weight=weight))
    
    return graph

def create_random_graph(num_nodes: int = 10, connection_prob: float = 0.3) -> Graph:
    """Create a random graph for testing."""
    import random
    graph = Graph()
    
    # Create nodes at random positions
    for i in range(num_nodes):
        node_id = f"node_{i}"
        x = random.uniform(100, 700)
        y = random.uniform(100, 500)
        node = Node(id=node_id, x=x, y=y, label=f"Node {i}")
        graph.add_node(node)
    
    # Create edges with given probability
    node_list = list(graph.nodes.keys())
    for i, source in enumerate(node_list):
        for target in node_list[i+1:]:
            if random.random() < connection_prob:
                # Weight based on Euclidean distance
                src_node = graph.nodes[source]
                tgt_node = graph.nodes[target]
                distance = math.sqrt(
                    (src_node.x - tgt_node.x)**2 + (src_node.y - tgt_node.y)**2
                )
                weight = distance / 10.0
                graph.add_edge(Edge(source=source, target=target, weight=weight))
    
    return graph

if __name__ == "__main__":
    # Create a sample grid graph
    print("Creating sample grid graph...")
    graph = create_grid_graph(rows=6, cols=6, spacing=80.0)
    
    # Save to file
    output_file = "sample_grid_graph.json"
    graph.to_json(output_file)
    print(f"Sample graph saved to {output_file}")
    print(f"  Nodes: {len(graph.nodes)}")
    print(f"  Edges: {len(graph.edges)}")
    
    # Create a random graph
    print("\nCreating sample random graph...")
    random_graph = create_random_graph(num_nodes=15, connection_prob=0.25)
    
    output_file2 = "sample_random_graph.json"
    random_graph.to_json(output_file2)
    print(f"Sample random graph saved to {output_file2}")
    print(f"  Nodes: {len(random_graph.nodes)}")
    print(f"  Edges: {len(random_graph.edges)}")

