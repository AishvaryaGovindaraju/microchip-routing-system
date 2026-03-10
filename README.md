# GUI-Based Dijkstra Microchip Routing System

A comprehensive graphical user interface system for interactive microchip routing based on Dijkstra's algorithm with advanced optimizations.

## Features

### Core Functionality
- **Interactive Graph Editor**: Create, edit, and delete nodes and edges with mouse interactions
- **Advanced Dijkstra Algorithm**: Optimized routing with multiple enhancements:
  - Parallel multi-source processing
  - Optimized priority queue
  - Path caching for improved performance
  - Dynamic graph updates
  - Modular subgraph handling
  - Real-time performance monitoring

### User Interface Components
- **Graph Visual Editor**: Interactive canvas with zoom, pan, and node/edge manipulation
- **Routing Controls**: Single path and batch routing with real-time progress
- **Algorithm Settings**: Enable/disable optimizations for experimentation
- **Visualization**: Dynamic path highlighting, congestion visualization, and weight display
- **Analytics Dashboard**: Performance statistics, cache hit rates, and computation times
- **Data Management**: Import/export graphs in JSON format, session save/load

### Advanced Features
- **Automated Rerouting**: Detect congestion and automatically find alternative paths
- **Congestion Penalties**: Adjustable penalties for congested edges
- **Real-time Monitoring**: Live statistics and logging console
- **Batch Processing**: Route multiple source-target pairs simultaneously

## Installation

### Prerequisites
- Python 3.7 or higher
- Tkinter (usually included with Python)

### Setup
1. Clone or download this repository
2. Ensure Python 3.7+ is installed
3. No additional packages required (uses Python standard library)

```bash
# Verify Python installation
python --version

# Run the application
python gui_main.py
```

## Usage

### Getting Started

1. **Launch the Application**
   ```bash
   python gui_main.py
   ```

2. **Create a Graph**
   - Select "Add Node" mode and click on the canvas to add nodes
   - Select "Add Edge" mode, click on a source node, then click on a target node
   - Nodes are automatically connected with weights based on Euclidean distance

3. **Find Shortest Paths**
   - Go to the "Routing" tab
   - Enter source and target node IDs
   - Click "Find Path" to compute and visualize the shortest path

4. **Edit Graph Properties**
   - Right-click on nodes or edges to access context menus
   - Edit node labels and edge weights
   - Use "Delete" mode to remove nodes or edges

### Graph Editor Modes

- **Select**: Click to select nodes/edges, drag to move nodes
- **Add Node**: Click on canvas to create new nodes
- **Add Edge**: Click source node, then target node to create edge
- **Delete**: Click on nodes or edges to delete them

### Routing Features

#### Single Path Routing
- Enter source and target node IDs
- Click "Find Path" to compute shortest path
- Path is highlighted in red on the canvas

#### Batch Routing
- Enter comma-separated lists of sources and targets
- Click "Batch Route" to compute all paths
- Results are displayed in the log console

#### Congestion Control
- Adjust congestion penalty slider
- Select an edge and click "Apply to Selected Edge"
- Use "Auto Reroute" to find alternative paths avoiding congestion

### Algorithm Settings

- **Enable Path Caching**: Cache computed paths for faster subsequent queries
- **Enable Parallel Processing**: Use multi-threading for batch routing
- **Enable Modular Subgraphs**: Use subgraph optimization for large graphs

### Data Management

#### Save Graph
- Go to "Graph Editor" tab
- Click "Save Graph" to export current graph to JSON

#### Load Graph
- Click "Load Graph" to import a previously saved graph

#### Export Solution
- After finding a path, click "Export Solution" to save the routing solution

### Analytics

- View performance statistics in the "Analytics" tab
- Monitor cache hit rates, computation times, and node visits
- Reset statistics to start fresh measurements

## Project Structure

```
.
├── gui_main.py              # Main GUI application
├── dijkstra_system.py       # Advanced Dijkstra algorithm implementation
├── graph_structures.py      # Graph data structures (Node, Edge, Graph)
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## Architecture

The system follows a modular architecture:

```
┌───────────────────────────────────────────────┐
│            GUI Layer (Tkinter)                 │
│  ┌─────────────────────────────────────────┐  │
│  │  Interactive Graph Canvas                 │  │
│  │  Control Panels: Parameters, Options     │  │
│  │  Status Bar & Logs                        │  │
│  └─────────────────────────────────────────┘  │
│         ▲                         ▲             │
│         │                         │             │
│  ┌──────┴─────────────────────────┴────────┐   │
│  │          Backend Core System                 │
│  │  ┌────────────────────────────────────┐   │
│  │  │ AdvancedDijkstraSystem Class         │   │
│  │  │ - Algorithm Engine                   │   │
│  │  │ - Cache & Dynamic Update Manager     │   │
│  │  │ - Modular Subgraph & Parallel Logic  │   │
│  │  └────────────────────────────────────┘   │
│  │  ┌────────────────────────────────────┐   │
│  │  │ Graph Data Structures                │   │
│  │  │ - Node, Edge, Graph Classes          │   │
│  │  └────────────────────────────────────┘   │
│  └───────────────────────────────────────────┘
└───────────────────────────────────────────────┘
```

## Algorithm Optimizations

1. **Path Caching**: Stores computed paths to avoid redundant calculations
2. **Parallel Processing**: Multi-threaded batch routing for multiple source-target pairs
3. **Dynamic Updates**: Efficient cache invalidation when graph changes
4. **Modular Subgraphs**: Process only relevant graph regions for faster computation
5. **Priority Queue Optimization**: Efficient heap-based implementation
6. **Performance Monitoring**: Real-time tracking of algorithm performance

## File Formats

### Graph JSON Format
```json
{
  "nodes": [
    {
      "id": "node_0",
      "x": 100.0,
      "y": 200.0,
      "label": "Node 0"
    }
  ],
  "edges": [
    {
      "source": "node_0",
      "target": "node_1",
      "weight": 10.5,
      "congestion_penalty": 0.0
    }
  ]
}
```

## Future Enhancements

- A* heuristic integration for further speed improvements
- Advanced visualization with matplotlib for performance graphs
- Multi-user collaboration support via network sync
- Export to standard microchip layout formats (GDSII, custom XML)
- Additional graph generation algorithms (grid, random, etc.)

## Troubleshooting

### Common Issues

1. **Tkinter not found**: Install Python with Tkinter support or use `sudo apt-get install python3-tk` on Linux
2. **Graph not displaying**: Ensure nodes have valid coordinates
3. **Path not found**: Check that source and target nodes exist and are connected

## Contributing

This is an educational project. Feel free to extend and modify for your needs.

## License

This project is provided as-is for educational and research purposes.

## Author

Developed as part of a graph algorithms project for microchip routing applications.

