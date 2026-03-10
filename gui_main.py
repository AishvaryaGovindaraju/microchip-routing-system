"""
Main GUI application for Dijkstra Microchip Routing System.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import math
import time
from typing import Optional, List, Tuple, Dict
from graph_structures import Graph, Node, Edge
from dijkstra_system import AdvancedDijkstraSystem


class GraphCanvas(tk.Canvas):
    """Interactive canvas for graph visualization and editing."""
    
    def __init__(self, parent, width=800, height=600, **kwargs):
        super().__init__(parent, width=width, height=height, bg="white", **kwargs)
        self.graph = Graph()
        self.dijkstra_system: Optional[AdvancedDijkstraSystem] = None
        self.node_radius = 15
        self.selected_node: Optional[str] = None
        self.selected_edge: Optional[Tuple[str, str]] = None
        self.mode = "select"  # select, add_node, add_edge, delete
        self.current_path: List[str] = []
        self.zoom_level = 1.0
        self.pan_x = 0
        self.pan_y = 0
        self.show_weights = True
        self.show_congestion = True
        
        # Bind events
        self.bind("<Button-1>", self.on_click)
        self.bind("<Button-3>", self.on_right_click)
        self.bind("<B1-Motion>", self.on_drag)
        self.bind("<ButtonRelease-1>", self.on_release)
        self.bind("<MouseWheel>", self.on_zoom)
        self.bind("<Button-4>", self.on_zoom)
        self.bind("<Button-5>", self.on_zoom)
        
        self.draw_graph()
    
    def set_graph(self, graph: Graph) -> None:
        """Set the graph to display."""
        self.graph = graph
        self.draw_graph()
    
    def set_dijkstra_system(self, system: AdvancedDijkstraSystem) -> None:
        """Set the Dijkstra system for routing."""
        self.dijkstra_system = system
    
    def set_mode(self, mode: str) -> None:
        """Set the interaction mode."""
        self.mode = mode
        if mode == "add_node":
            self.config(cursor="crosshair")
        elif mode == "delete":
            self.config(cursor="target")
        else:
            self.config(cursor="arrow")
    
    def set_path(self, path: List[str]) -> None:
        """Highlight a path on the graph."""
        self.current_path = path
        self.draw_graph()
    
    def clear_path(self) -> None:
        """Clear the highlighted path."""
        self.current_path = []
        self.draw_graph()
    
    def on_click(self, event) -> None:
        """Handle mouse click events."""
        x, y = self.canvasx(event.x), self.canvasy(event.y)
        
        if self.mode == "add_node":
            self.add_node_at(x, y)
        elif self.mode == "delete":
            self.delete_at(x, y)
        elif self.mode == "add_edge":
            self.start_edge_at(x, y)
        elif self.mode == "select":
            self.select_at(x, y)
    
    def on_right_click(self, event) -> None:
        """Handle right-click context menu."""
        x, y = self.canvasx(event.x), self.canvasy(event.y)
        node = self.get_node_at(x, y)
        
        if node:
            self.show_node_menu(event, node)
        else:
            edge = self.get_edge_at(x, y)
            if edge:
                self.show_edge_menu(event, edge)
    
    def on_drag(self, event) -> None:
        """Handle mouse drag events."""
        if self.mode == "select" and self.selected_node:
            x, y = self.canvasx(event.x), self.canvasy(event.y)
            node = self.graph.nodes.get(self.selected_node)
            if node:
                node.x = x
                node.y = y
                self.draw_graph()
    
    def on_release(self, event) -> None:
        """Handle mouse release events."""
        if self.mode == "add_edge" and self.selected_node:
            x, y = self.canvasx(event.x), self.canvasy(event.y)
            target_node = self.get_node_at(x, y)
            if target_node and target_node != self.selected_node:
                self.add_edge(self.selected_node, target_node)
            self.selected_node = None
            self.draw_graph()
    
    def on_zoom(self, event) -> None:
        """Handle zoom events."""
        if event.delta > 0 or event.num == 4:
            self.zoom_level *= 1.1
        else:
            self.zoom_level /= 1.1
        self.zoom_level = max(0.5, min(3.0, self.zoom_level))
        self.draw_graph()
    
    def get_node_at(self, x: float, y: float) -> Optional[str]:
        """Get node ID at given coordinates."""
        for node_id, node in self.graph.nodes.items():
            dx = node.x - x
            dy = node.y - y
            if math.sqrt(dx*dx + dy*dy) <= self.node_radius * self.zoom_level:
                return node_id
        return None
    
    def get_edge_at(self, x: float, y: float) -> Optional[Tuple[str, str]]:
        """Get edge at given coordinates."""
        for (src, tgt), edge in self.graph.edges.items():
            src_node = self.graph.nodes.get(src)
            tgt_node = self.graph.nodes.get(tgt)
            if not src_node or not tgt_node:
                continue
            
            # Check distance from point to line segment
            dist = self.point_to_line_distance(
                x, y, src_node.x, src_node.y, tgt_node.x, tgt_node.y
            )
            if dist < 5 * self.zoom_level:
                return (src, tgt)
        return None
    
    def point_to_line_distance(self, px: float, py: float, 
                               x1: float, y1: float, x2: float, y2: float) -> float:
        """Calculate distance from point to line segment."""
        A = px - x1
        B = py - y1
        C = x2 - x1
        D = y2 - y1
        
        dot = A * C + B * D
        len_sq = C * C + D * D
        param = dot / len_sq if len_sq != 0 else -1
        
        if param < 0:
            xx, yy = x1, y1
        elif param > 1:
            xx, yy = x2, y2
        else:
            xx, yy = x1 + param * C, y1 + param * D
        
        dx = px - xx
        dy = py - yy
        return math.sqrt(dx*dx + dy*dy)
    
    def add_node_at(self, x: float, y: float) -> None:
        """Add a new node at given coordinates."""
        node_id = f"node_{len(self.graph.nodes)}"
        node = Node(id=node_id, x=x, y=y, label=node_id)
        self.graph.add_node(node)
        if self.dijkstra_system:
            self.dijkstra_system.graph = self.graph
        self.draw_graph()
    
    def delete_at(self, x: float, y: float) -> None:
        """Delete node or edge at given coordinates."""
        node = self.get_node_at(x, y)
        if node:
            self.graph.remove_node(node)
            if self.dijkstra_system:
                self.dijkstra_system.invalidate_cache(node)
                self.dijkstra_system.graph = self.graph
            self.draw_graph()
            return
        
        edge = self.get_edge_at(x, y)
        if edge:
            self.graph.remove_edge(edge[0], edge[1])
            if self.dijkstra_system:
                self.dijkstra_system.invalidate_cache(edge[0])
                self.dijkstra_system.invalidate_cache(edge[1])
                self.dijkstra_system.graph = self.graph
            self.draw_graph()
    
    def start_edge_at(self, x: float, y: float) -> None:
        """Start drawing an edge from given coordinates."""
        node = self.get_node_at(x, y)
        if node:
            self.selected_node = node
    
    def add_edge(self, source: str, target: str) -> None:
        """Add an edge between two nodes with user-specified weight."""
        # Check if edge already exists
        if self.graph.get_edge(source, target):
            messagebox.showinfo("Info", "Edge already exists between these nodes")
            return
        
        # Show dialog to enter weight
        dialog = tk.Toplevel(self)
        dialog.title("Add Edge")
        dialog.geometry("350x180")
        dialog.transient(self.master if hasattr(self, 'master') else None)
        dialog.grab_set()
        
        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
        
        tk.Label(dialog, text=f"Add Edge: {source} → {target}", 
                font=("Arial", 10, "bold")).pack(pady=10)
        
        tk.Label(dialog, text="Enter Edge Weight:", font=("Arial", 9)).pack(pady=5)
        
        # Calculate suggested weight based on distance
        src_node = self.graph.nodes[source]
        tgt_node = self.graph.nodes[target]
        suggested_weight = math.sqrt(
            (src_node.x - tgt_node.x)**2 + (src_node.y - tgt_node.y)**2
        ) / 10.0
        
        weight_entry = tk.Entry(dialog, width=25, font=("Arial", 10))
        weight_entry.insert(0, f"{suggested_weight:.2f}")
        weight_entry.pack(pady=5)
        weight_entry.select_range(0, tk.END)
        weight_entry.focus()
        
        tk.Label(dialog, text=f"(Suggested: {suggested_weight:.2f} based on distance)", 
                font=("Arial", 8), fg="gray").pack()
        
        def save():
            try:
                weight = float(weight_entry.get())
                if weight < 0:
                    messagebox.showerror("Error", "Weight must be non-negative")
                    return
                
                edge = Edge(source=source, target=target, weight=weight)
                self.graph.add_edge(edge)
                if self.dijkstra_system:
                    self.dijkstra_system.graph = self.graph
                self.draw_graph()
                dialog.destroy()
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid number for weight")
        
        def cancel():
            dialog.destroy()
            self.selected_node = None
        
        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=15)
        tk.Button(button_frame, text="Add Edge", command=save, 
                 width=12, bg="#4CAF50", fg="white", font=("Arial", 9)).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Cancel", command=cancel, 
                 width=12, bg="#f44336", fg="white", font=("Arial", 9)).pack(side=tk.LEFT, padx=5)
        
        # Bind Enter key
        weight_entry.bind("<Return>", lambda e: save())
        dialog.bind("<Escape>", lambda e: cancel())
    
    def select_at(self, x: float, y: float) -> None:
        """Select node or edge at given coordinates."""
        node = self.get_node_at(x, y)
        if node:
            self.selected_node = node
            self.selected_edge = None
        else:
            edge = self.get_edge_at(x, y)
            if edge:
                self.selected_edge = edge
                self.selected_node = None
            else:
                self.selected_node = None
                self.selected_edge = None
        self.draw_graph()
    
    def show_node_menu(self, event, node_id: str) -> None:
        """Show context menu for node."""
        menu = tk.Menu(self, tearoff=0)
        menu.add_command(label=f"Edit Node: {node_id}", 
                        command=lambda: self.edit_node(node_id))
        menu.add_command(label="Delete Node", 
                        command=lambda: self.delete_node(node_id))
        menu.post(event.x_root, event.y_root)
    
    def show_edge_menu(self, event, edge: Tuple[str, str]) -> None:
        """Show context menu for edge."""
        menu = tk.Menu(self, tearoff=0)
        menu.add_command(label="Edit Weight", 
                        command=lambda: self.edit_edge_weight(edge))
        menu.add_command(label="Delete Edge", 
                        command=lambda: self.delete_edge(edge))
        menu.post(event.x_root, event.y_root)
    
    def edit_node(self, node_id: str) -> None:
        """Edit node properties."""
        node = self.graph.nodes.get(node_id)
        if not node:
            return
        
        dialog = tk.Toplevel(self)
        dialog.title("Edit Node")
        dialog.geometry("300x150")
        
        tk.Label(dialog, text="Node ID:").pack(pady=5)
        id_entry = tk.Entry(dialog, width=30)
        id_entry.insert(0, node.id)
        id_entry.pack(pady=5)
        
        tk.Label(dialog, text="Label:").pack(pady=5)
        label_entry = tk.Entry(dialog, width=30)
        label_entry.insert(0, node.label)
        label_entry.pack(pady=5)
        
        def save():
            node.label = label_entry.get()
            self.draw_graph()
            dialog.destroy()
        
        tk.Button(dialog, text="Save", command=save).pack(pady=10)
    
    def edit_edge_weight(self, edge: Tuple[str, str]) -> None:
        """Edit edge weight."""
        edge_obj = self.graph.get_edge(edge[0], edge[1])
        if not edge_obj:
            return
        
        dialog = tk.Toplevel(self)
        dialog.title("Edit Edge Weight")
        dialog.geometry("300x120")
        
        tk.Label(dialog, text=f"Edge: {edge[0]} -> {edge[1]}").pack(pady=5)
        tk.Label(dialog, text="Weight:").pack(pady=5)
        weight_entry = tk.Entry(dialog, width=30)
        weight_entry.insert(0, str(edge_obj.weight))
        weight_entry.pack(pady=5)
        
        def save():
            try:
                weight = float(weight_entry.get())
                self.graph.update_edge_weight(edge[0], edge[1], weight)
                if self.dijkstra_system:
                    self.dijkstra_system.invalidate_cache(edge[0])
                    self.dijkstra_system.invalidate_cache(edge[1])
                self.draw_graph()
                dialog.destroy()
            except ValueError:
                messagebox.showerror("Error", "Invalid weight value")
        
        tk.Button(dialog, text="Save", command=save).pack(pady=10)
    
    def delete_node(self, node_id: str) -> None:
        """Delete a node."""
        self.graph.remove_node(node_id)
        if self.dijkstra_system:
            self.dijkstra_system.invalidate_cache(node_id)
            self.dijkstra_system.graph = self.graph
        self.draw_graph()
    
    def delete_edge(self, edge: Tuple[str, str]) -> None:
        """Delete an edge."""
        self.graph.remove_edge(edge[0], edge[1])
        if self.dijkstra_system:
            self.dijkstra_system.invalidate_cache(edge[0])
            self.dijkstra_system.invalidate_cache(edge[1])
            self.dijkstra_system.graph = self.graph
        self.draw_graph()
    
    def draw_graph(self) -> None:
        """Draw the graph on the canvas."""
        self.delete("all")
        
        # Draw edges
        for (src, tgt), edge in self.graph.edges.items():
            src_node = self.graph.nodes.get(src)
            tgt_node = self.graph.nodes.get(tgt)
            if not src_node or not tgt_node:
                continue
            
            # Check if edge is in current path
            is_in_path = False
            if self.current_path:
                for i in range(len(self.current_path) - 1):
                    if (self.current_path[i] == src and self.current_path[i+1] == tgt) or \
                       (self.current_path[i] == tgt and self.current_path[i+1] == src):
                        is_in_path = True
                        break
            
            # Edge color based on path and congestion
            if is_in_path:
                color = "red"
                width = 3
            elif self.show_congestion and edge.congestion_penalty > 0:
                # Color based on congestion (yellow to red)
                intensity = min(1.0, edge.congestion_penalty)
                color = f"#{int(255):02x}{int(255*(1-intensity)):02x}00"
                width = 2
            else:
                color = "gray"
                width = 1
            
            self.create_line(
                src_node.x, src_node.y, tgt_node.x, tgt_node.y,
                fill=color, width=width, tags="edge"
            )
            
            # Draw edge weight
            if self.show_weights:
                mid_x = (src_node.x + tgt_node.x) / 2
                mid_y = (src_node.y + tgt_node.y) / 2
                weight_text = f"{edge.weight:.1f}"
                if edge.congestion_penalty > 0:
                    weight_text += f" (+{edge.congestion_penalty:.1f})"
                self.create_text(
                    mid_x, mid_y, text=weight_text,
                    fill="blue", font=("Arial", 8), tags="edge_label"
                )
        
        # Draw nodes
        for node_id, node in self.graph.nodes.items():
            # Node color based on selection and path
            if node_id == self.selected_node:
                fill = "blue"
                outline = "darkblue"
            elif node_id in self.current_path:
                fill = "red"
                outline = "darkred"
            else:
                fill = "lightblue"
                outline = "black"
            
            self.create_oval(
                node.x - self.node_radius, node.y - self.node_radius,
                node.x + self.node_radius, node.y + self.node_radius,
                fill=fill, outline=outline, width=2, tags="node"
            )
            
            # Draw node label
            label = node.label if node.label else node_id
            self.create_text(
                node.x, node.y - self.node_radius - 10,
                text=label, fill="black", font=("Arial", 9), tags="node_label"
            )


class RoutingApp:
    """Main application window."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Dijkstra Microchip Routing System - Advanced Graph Analysis Tool")
        self.root.geometry("1500x950")
        self.root.configure(bg="#f0f0f0")
        
        # Configure style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TNotebook.Tab', padding=[12, 6])
        style.configure('TLabelFrame', font=('Arial', 9, 'bold'))
        
        self.graph = Graph()
        self.dijkstra_system = AdvancedDijkstraSystem(self.graph)
        
        self.setup_ui()
        self.update_status("Ready - Click 'Add Node' to start creating your microchip routing graph")
    
    def setup_ui(self) -> None:
        """Setup the user interface."""
        # Create main paned window
        main_paned = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_paned.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Left panel: Controls
        left_frame = ttk.Frame(main_paned)
        main_paned.add(left_frame, weight=1)
        
        # Right panel: Graph canvas
        right_frame = ttk.Frame(main_paned)
        main_paned.add(right_frame, weight=3)
        
        self.setup_control_panel(left_frame)
        self.setup_graph_panel(right_frame)
    
    def setup_control_panel(self, parent) -> None:
        """Setup the control panel."""
        # Notebook for tabs
        notebook = ttk.Notebook(parent)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # Graph Editor Tab
        editor_frame = ttk.Frame(notebook)
        notebook.add(editor_frame, text="Graph Editor")
        self.setup_editor_tab(editor_frame)
        
        # Routing Tab
        routing_frame = ttk.Frame(notebook)
        notebook.add(routing_frame, text="Routing")
        self.setup_routing_tab(routing_frame)
        
        # Settings Tab
        settings_frame = ttk.Frame(notebook)
        notebook.add(settings_frame, text="Settings")
        self.setup_settings_tab(settings_frame)
        
        # Analytics Tab
        analytics_frame = ttk.Frame(notebook)
        notebook.add(analytics_frame, text="Analytics")
        self.setup_analytics_tab(analytics_frame)
        
        # Status bar
        self.status_bar = tk.Label(parent, text="Ready", relief=tk.SUNKEN, anchor=tk.W, 
                                   bg="#e0e0e0", font=('Arial', 9))
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X, pady=(5, 0))
    
    def setup_editor_tab(self, parent) -> None:
        """Setup graph editor controls."""
        # Mode selection
        mode_frame = ttk.LabelFrame(parent, text="Edit Mode")
        mode_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.mode_var = tk.StringVar(value="select")
        ttk.Radiobutton(mode_frame, text="Select", variable=self.mode_var, 
                       value="select", command=self.on_mode_change).pack(anchor=tk.W)
        ttk.Radiobutton(mode_frame, text="Add Node", variable=self.mode_var, 
                       value="add_node", command=self.on_mode_change).pack(anchor=tk.W)
        ttk.Radiobutton(mode_frame, text="Add Edge", variable=self.mode_var, 
                       value="add_edge", command=self.on_mode_change).pack(anchor=tk.W)
        ttk.Radiobutton(mode_frame, text="Delete", variable=self.mode_var, 
                       value="delete", command=self.on_mode_change).pack(anchor=tk.W)
        
        # File operations
        file_frame = ttk.LabelFrame(parent, text="File Operations")
        file_frame.pack(fill=tk.X, padx=5, pady=5)
        
        btn_style = {'width': 20, 'font': ('Arial', 9)}
        tk.Button(file_frame, text="📄 New Graph", command=self.new_graph, 
                 bg="#2196F3", fg="white", **btn_style).pack(fill=tk.X, pady=3, padx=5)
        tk.Button(file_frame, text="📂 Load Graph", command=self.load_graph, 
                 bg="#4CAF50", fg="white", **btn_style).pack(fill=tk.X, pady=3, padx=5)
        tk.Button(file_frame, text="💾 Save Graph", command=self.save_graph, 
                 bg="#FF9800", fg="white", **btn_style).pack(fill=tk.X, pady=3, padx=5)
        tk.Button(file_frame, text="📤 Export Solution", command=self.export_solution, 
                 bg="#9C27B0", fg="white", **btn_style).pack(fill=tk.X, pady=3, padx=5)
        
        # Display options
        display_frame = ttk.LabelFrame(parent, text="Display Options")
        display_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.show_weights_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(display_frame, text="Show Weights", 
                       variable=self.show_weights_var,
                       command=self.on_display_change).pack(anchor=tk.W)
        
        self.show_congestion_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(display_frame, text="Show Congestion", 
                       variable=self.show_congestion_var,
                       command=self.on_display_change).pack(anchor=tk.W)
    
    def setup_routing_tab(self, parent) -> None:
        """Setup routing controls."""
        # Source and target selection
        path_frame = ttk.LabelFrame(parent, text="Single Path Routing")
        path_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(path_frame, text="Source:").pack(anchor=tk.W)
        self.source_entry = ttk.Entry(path_frame)
        self.source_entry.pack(fill=tk.X, pady=2)
        
        ttk.Label(path_frame, text="Target:").pack(anchor=tk.W, pady=(5,0))
        self.target_entry = ttk.Entry(path_frame)
        self.target_entry.pack(fill=tk.X, pady=2)
        
        tk.Button(path_frame, text="🔍 Find Path", command=self.find_path, 
                 bg="#2196F3", fg="white", font=('Arial', 9, 'bold'), 
                 width=20).pack(fill=tk.X, pady=5, padx=5)
        tk.Button(path_frame, text="🗑️ Clear Path", command=self.clear_path, 
                 bg="#f44336", fg="white", font=('Arial', 9), 
                 width=20).pack(fill=tk.X, pady=2, padx=5)
        
        # Batch routing
        batch_frame = ttk.LabelFrame(parent, text="Batch Routing")
        batch_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(batch_frame, text="Sources (comma-separated):").pack(anchor=tk.W)
        self.sources_entry = ttk.Entry(batch_frame)
        self.sources_entry.pack(fill=tk.X, pady=2)
        
        ttk.Label(batch_frame, text="Targets (comma-separated):").pack(anchor=tk.W, pady=(5,0))
        self.targets_entry = ttk.Entry(batch_frame)
        self.targets_entry.pack(fill=tk.X, pady=2)
        
        tk.Button(batch_frame, text="⚡ Batch Route", command=self.batch_route, 
                 bg="#FF5722", fg="white", font=('Arial', 9, 'bold'), 
                 width=20).pack(fill=tk.X, pady=5, padx=5)
        
        # Congestion control
        congestion_frame = ttk.LabelFrame(parent, text="Congestion Control")
        congestion_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(congestion_frame, text="Congestion Penalty:").pack(anchor=tk.W)
        self.congestion_var = tk.DoubleVar(value=0.0)
        congestion_scale = ttk.Scale(congestion_frame, from_=0.0, to=10.0, 
                                    variable=self.congestion_var, orient=tk.HORIZONTAL)
        congestion_scale.pack(fill=tk.X, pady=2)
        
        tk.Button(congestion_frame, text="⚠️ Apply Congestion", 
                 command=self.apply_congestion, bg="#FF9800", fg="white", 
                 font=('Arial', 9), width=20).pack(fill=tk.X, pady=3, padx=5)
        tk.Button(congestion_frame, text="🔄 Auto Reroute", 
                 command=self.auto_reroute, bg="#009688", fg="white", 
                 font=('Arial', 9, 'bold'), width=20).pack(fill=tk.X, pady=3, padx=5)
    
    def setup_settings_tab(self, parent) -> None:
        """Setup algorithm settings."""
        # Algorithm options
        algo_frame = ttk.LabelFrame(parent, text="Algorithm Options")
        algo_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.use_cache_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(algo_frame, text="Enable Path Caching", 
                       variable=self.use_cache_var,
                       command=self.on_settings_change).pack(anchor=tk.W)
        
        self.use_parallel_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(algo_frame, text="Enable Parallel Processing", 
                       variable=self.use_parallel_var,
                       command=self.on_settings_change).pack(anchor=tk.W)
        
        self.use_modular_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(algo_frame, text="Enable Modular Subgraphs", 
                       variable=self.use_modular_var,
                       command=self.on_settings_change).pack(anchor=tk.W)
        
        # Cache management
        cache_frame = ttk.LabelFrame(parent, text="Cache Management")
        cache_frame.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Button(cache_frame, text="🗑️ Clear Cache", 
                 command=self.clear_cache, bg="#607D8B", fg="white", 
                 font=('Arial', 9), width=20).pack(fill=tk.X, pady=3, padx=5)
        tk.Button(cache_frame, text="🔄 Invalidate Node Cache", 
                 command=self.invalidate_node_cache, bg="#795548", fg="white", 
                 font=('Arial', 9), width=20).pack(fill=tk.X, pady=3, padx=5)
    
    def setup_analytics_tab(self, parent) -> None:
        """Setup analytics and statistics."""
        # Statistics display
        stats_frame = ttk.LabelFrame(parent, text="Performance Statistics")
        stats_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.stats_text = scrolledtext.ScrolledText(stats_frame, height=15, width=30)
        self.stats_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        tk.Button(stats_frame, text="📊 Refresh Statistics", 
                 command=self.update_statistics, bg="#2196F3", fg="white", 
                 font=('Arial', 9), width=20).pack(fill=tk.X, padx=5, pady=3)
        tk.Button(stats_frame, text="🔄 Reset Statistics", 
                 command=self.reset_statistics, bg="#f44336", fg="white", 
                 font=('Arial', 9), width=20).pack(fill=tk.X, padx=5, pady=3)
    
    def setup_graph_panel(self, parent) -> None:
        """Setup the graph visualization panel."""
        # Toolbar
        toolbar = ttk.Frame(parent)
        toolbar.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(toolbar, text="Graph Canvas").pack(side=tk.LEFT)
        
        # Canvas with scrollbars
        canvas_frame = ttk.Frame(parent)
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.canvas = GraphCanvas(canvas_frame, width=1000, height=700)
        self.canvas.set_graph(self.graph)
        self.canvas.set_dijkstra_system(self.dijkstra_system)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Log console
        log_frame = ttk.LabelFrame(parent, text="Log Console")
        log_frame.pack(fill=tk.BOTH, expand=False, padx=5, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=6, 
                                                  font=('Consolas', 9), 
                                                  bg="#1e1e1e", fg="#d4d4d4")
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    def on_mode_change(self) -> None:
        """Handle mode change."""
        mode = self.mode_var.get()
        self.canvas.set_mode(mode)
        self.update_status(f"Mode: {mode}")
    
    def on_display_change(self) -> None:
        """Handle display option changes."""
        self.canvas.show_weights = self.show_weights_var.get()
        self.canvas.show_congestion = self.show_congestion_var.get()
        self.canvas.draw_graph()
    
    def on_settings_change(self) -> None:
        """Handle algorithm settings changes."""
        self.dijkstra_system.use_cache = self.use_cache_var.get()
        self.dijkstra_system.use_parallel = self.use_parallel_var.get()
        self.dijkstra_system.use_modular = self.use_modular_var.get()
        self.log("Algorithm settings updated")
    
    def find_path(self) -> None:
        """Find shortest path between source and target."""
        source = self.source_entry.get().strip()
        target = self.target_entry.get().strip()
        
        if not source or not target:
            messagebox.showwarning("Warning", "Please enter both source and target nodes")
            return
        
        if source not in self.graph.nodes:
            messagebox.showerror("Error", f"Source node '{source}' not found")
            return
        
        if target not in self.graph.nodes:
            messagebox.showerror("Error", f"Target node '{target}' not found")
            return
        
        try:
            start_time = time.time()
            path, distance = self.dijkstra_system.get_shortest_path(source, target)
            elapsed = time.time() - start_time
            
            if path:
                self.canvas.set_path(path)
                self.log(f"Path found: {' -> '.join(path)}")
                self.log(f"Distance: {distance:.2f}, Time: {elapsed*1000:.2f}ms")
                self.update_status(f"Path found: {distance:.2f}")
            else:
                messagebox.showinfo("No Path", "No path exists between the specified nodes")
                self.canvas.clear_path()
        except Exception as e:
            messagebox.showerror("Error", f"Error finding path: {str(e)}")
            self.log(f"Error: {str(e)}")
    
    def clear_path(self) -> None:
        """Clear the displayed path."""
        self.canvas.clear_path()
        self.update_status("Path cleared")
    
    def batch_route(self) -> None:
        """Perform batch routing."""
        sources_str = self.sources_entry.get().strip()
        targets_str = self.targets_entry.get().strip()
        
        if not sources_str or not targets_str:
            messagebox.showwarning("Warning", "Please enter both sources and targets")
            return
        
        sources = [s.strip() for s in sources_str.split(",")]
        targets = [t.strip() for t in targets_str.split(",")]
        
        # Validate nodes
        for node_id in sources + targets:
            if node_id not in self.graph.nodes:
                messagebox.showerror("Error", f"Node '{node_id}' not found")
                return
        
        try:
            start_time = time.time()
            results = self.dijkstra_system.multi_source_routing(sources, targets)
            elapsed = time.time() - start_time
            
            self.log(f"Batch routing completed: {len(results)} paths in {elapsed*1000:.2f}ms")
            for (src, tgt), (path, dist) in results.items():
                if path:
                    self.log(f"  {src} -> {tgt}: {dist:.2f} ({len(path)} nodes)")
                else:
                    self.log(f"  {src} -> {tgt}: No path")
            
            self.update_status(f"Batch routing: {len(results)} paths computed")
        except Exception as e:
            messagebox.showerror("Error", f"Error in batch routing: {str(e)}")
            self.log(f"Error: {str(e)}")
    
    def apply_congestion(self) -> None:
        """Apply congestion penalty to selected edge."""
        edge = self.canvas.selected_edge
        if not edge:
            messagebox.showwarning("Warning", "Please select an edge first")
            return
        
        penalty = self.congestion_var.get()
        self.graph.update_congestion_penalty(edge[0], edge[1], penalty)
        self.dijkstra_system.update_congestion_penalties({edge: penalty})
        self.canvas.draw_graph()
        self.log(f"Applied congestion penalty {penalty:.2f} to edge {edge[0]} -> {edge[1]}")
    
    def auto_reroute(self) -> None:
        """Automatically reroute current path avoiding congestion."""
        source = self.source_entry.get().strip()
        target = self.target_entry.get().strip()
        
        if not source or not target:
            messagebox.showwarning("Warning", "Please enter both source and target nodes")
            return
        
        try:
            path, distance = self.dijkstra_system.automated_reroute(source, target)
            if path:
                self.canvas.set_path(path)
                self.log(f"Rerouted path: {' -> '.join(path)}")
                self.log(f"New distance: {distance:.2f}")
                self.update_status(f"Rerouted: {distance:.2f}")
            else:
                messagebox.showinfo("No Path", "No alternative path found")
        except Exception as e:
            messagebox.showerror("Error", f"Error in rerouting: {str(e)}")
    
    def clear_cache(self) -> None:
        """Clear the path cache."""
        self.dijkstra_system.invalidate_cache()
        self.log("Cache cleared")
        self.update_status("Cache cleared")
    
    def invalidate_node_cache(self) -> None:
        """Invalidate cache for selected node."""
        node = self.canvas.selected_node
        if not node:
            messagebox.showwarning("Warning", "Please select a node first")
            return
        
        self.dijkstra_system.invalidate_cache(node)
        self.log(f"Cache invalidated for node: {node}")
    
    def update_statistics(self) -> None:
        """Update and display statistics."""
        stats = self.dijkstra_system.get_statistics()
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(tk.END, "Performance Statistics\n")
        self.stats_text.insert(tk.END, "=" * 30 + "\n\n")
        for key, value in stats.items():
            if isinstance(value, float):
                self.stats_text.insert(tk.END, f"{key}: {value:.4f}\n")
            else:
                self.stats_text.insert(tk.END, f"{key}: {value}\n")
    
    def reset_statistics(self) -> None:
        """Reset performance statistics."""
        self.dijkstra_system.reset_statistics()
        self.log("Statistics reset")
        self.update_statistics()
    
    def new_graph(self) -> None:
        """Create a new empty graph."""
        if messagebox.askyesno("New Graph", "Create a new graph? Current graph will be lost."):
            self.graph = Graph()
            self.dijkstra_system = AdvancedDijkstraSystem(self.graph)
            self.canvas.set_graph(self.graph)
            self.canvas.set_dijkstra_system(self.dijkstra_system)
            self.canvas.clear_path()
            self.log("New graph created")
            self.update_status("New graph created")
    
    def load_graph(self) -> None:
        """Load graph from file."""
        filepath = filedialog.askopenfilename(
            title="Load Graph",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filepath:
            try:
                self.graph = Graph.from_json(filepath)
                self.dijkstra_system = AdvancedDijkstraSystem(self.graph)
                self.canvas.set_graph(self.graph)
                self.canvas.set_dijkstra_system(self.dijkstra_system)
                self.canvas.clear_path()
                self.log(f"Graph loaded from {filepath}")
                self.update_status(f"Graph loaded: {len(self.graph.nodes)} nodes, {len(self.graph.edges)} edges")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load graph: {str(e)}")
    
    def save_graph(self) -> None:
        """Save graph to file."""
        filepath = filedialog.asksaveasfilename(
            title="Save Graph",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filepath:
            try:
                self.graph.to_json(filepath)
                self.log(f"Graph saved to {filepath}")
                self.update_status("Graph saved")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save graph: {str(e)}")
    
    def export_solution(self) -> None:
        """Export routing solution."""
        if not self.canvas.current_path:
            messagebox.showwarning("Warning", "No path to export")
            return
        
        filepath = filedialog.asksaveasfilename(
            title="Export Solution",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("XML files", "*.xml"), ("All files", "*.*")]
        )
        if filepath:
            try:
                source = self.source_entry.get().strip() if hasattr(self, 'source_entry') else ""
                target = self.target_entry.get().strip() if hasattr(self, 'target_entry') else ""
                if source and target and self.canvas.current_path:
                    # Recalculate to get accurate distance
                    _, distance = self.dijkstra_system.get_shortest_path(source, target)
                else:
                    # Calculate distance from path
                    distance = 0.0
                    for i in range(len(self.canvas.current_path) - 1):
                        edge = self.graph.get_edge(self.canvas.current_path[i], self.canvas.current_path[i+1])
                        if edge:
                            distance += edge.weight + edge.congestion_penalty
                
                solution = {
                    "source": source,
                    "target": target,
                    "path": self.canvas.current_path,
                    "distance": distance,
                    "graph": self.graph.to_dict(),
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
                }
                import json
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(solution, f, indent=2, ensure_ascii=False)
                self.log(f"Solution exported to {filepath}")
                self.update_status("Solution exported")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export solution: {str(e)}")
    
    def log(self, message: str) -> None:
        """Add message to log console."""
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
    
    def update_status(self, message: str) -> None:
        """Update status bar."""
        self.status_bar.config(text=message)


def main():
    """Main entry point."""
    root = tk.Tk()
    app = RoutingApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

