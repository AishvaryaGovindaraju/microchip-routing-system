# Quick Reference Card - Dijkstra Microchip Routing System

## 🎯 How to Use Each Option

### 📝 GRAPH EDITOR TAB

#### Edit Modes (Radio Buttons)
1. **Select** → Click nodes/edges to select, drag to move
2. **Add Node** → Click canvas to create nodes
3. **Add Edge** → Click source node, then target node → **Enter weight in dialog**
4. **Delete** → Click nodes/edges to remove

#### File Operations
- **📄 New Graph** → Start fresh (clears current graph)
- **📂 Load Graph** → Open saved JSON file
- **💾 Save Graph** → Save current graph to JSON
- **📤 Export Solution** → Save routing path + graph

#### Display Options
- **Show Weights** → Toggle edge weight labels
- **Show Congestion** → Toggle congestion color coding

---

### 🔍 ROUTING TAB

#### Single Path Routing
1. Enter **Source** node ID (e.g., `node_0`)
2. Enter **Target** node ID (e.g., `node_4`)
3. Click **🔍 Find Path** → Path highlighted in red
4. Click **🗑️ Clear Path** → Remove highlighting

#### Batch Routing
1. Enter **Sources** (comma-separated): `node_0, node_1`
2. Enter **Targets** (comma-separated): `node_3, node_4`
3. Click **⚡ Batch Route** → Computes all combinations

#### Congestion Control
1. **Select an edge** (click on it in Select mode)
2. Adjust **Congestion Penalty** slider (0.0 - 10.0)
3. Click **⚠️ Apply Congestion** → Edge turns yellow/red
4. Click **🔄 Auto Reroute** → Finds path avoiding congestion

---

### ⚙️ SETTINGS TAB

#### Algorithm Options
- **Enable Path Caching** → Store computed paths (faster repeats)
- **Enable Parallel Processing** → Multi-threaded batch routing
- **Enable Modular Subgraphs** → Process only relevant regions

#### Cache Management
- **🗑️ Clear Cache** → Remove all cached paths
- **🔄 Invalidate Node Cache** → Clear cache for selected node

---

### 📊 ANALYTICS TAB

- **📊 Refresh Statistics** → Update performance metrics
- **🔄 Reset Statistics** → Clear all counters

**Metrics Shown:**
- Cache hit rate
- Average computation time
- Node visits
- Total paths computed

---

## 🎨 Visual Indicators

### Node Colors
- **Light Blue** → Normal node
- **Blue** → Selected node
- **Red** → Node in current path

### Edge Colors
- **Gray** → Normal edge
- **Yellow/Red** → Congested edge (intensity = penalty)
- **Red (thick)** → Edge in current path

### Edge Labels
- **Blue text** → Weight value
- **Format:** `10.5` or `10.5 (+2.0)` if congested

---

## ⌨️ Keyboard Shortcuts

- **Enter** → Confirm in dialogs
- **Escape** → Cancel dialogs
- **Mouse Wheel** → Zoom in/out
- **Right-click** → Context menu

---

## 🔧 Right-Click Menus

### On Node:
- Edit Node → Change label
- Delete Node → Remove node

### On Edge:
- Edit Weight → Change weight value
- Delete Edge → Remove connection

---

## 📋 Common Workflows

### Workflow 1: Basic Routing
```
1. Add Node mode → Create nodes
2. Add Edge mode → Connect nodes (enter weights)
3. Routing tab → Enter source & target
4. Find Path → See shortest path
```

### Workflow 2: With Congestion
```
1. Create graph (nodes + edges)
2. Select edge → Apply congestion penalty
3. Find Path → Path avoids congestion
4. Auto Reroute → Alternative path if needed
```

### Workflow 3: Batch Processing
```
1. Create complete graph
2. Routing tab → Batch Routing
3. Enter multiple sources & targets
4. Batch Route → All paths computed
```

---

## ⚠️ Important Notes

1. **Node IDs are case-sensitive** → `node_0` ≠ `Node_0`
2. **Weights must be numbers** → Enter numeric values only
3. **Nodes must be connected** → Add edges before routing
4. **Select edge first** → Before applying congestion
5. **UTF-8 encoding** → All files use UTF-8 (no encoding errors)

---

## 🐛 Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| "Node not found" | Check spelling, case sensitivity |
| "No path exists" | Add edges connecting source to target |
| Path not updating | Clear cache or invalidate node cache |
| Encoding error | Should be fixed (uses UTF-8) |
| Weight dialog not showing | Click source, then target (in Add Edge mode) |

---

## 💡 Pro Tips

1. **Use descriptive node IDs** → `pin_A1`, `gate_1` (easier to remember)
2. **Start with distance-based weights** → Adjust later
3. **Enable caching** → For iterative design
4. **Monitor statistics** → Check cache hit rate
5. **Save frequently** → Don't lose your work

---

## 📚 Documentation Files

- **USER_GUIDE.md** → Complete detailed guide
- **DEMO_SCRIPT.md** → Presentation script
- **README.md** → Project overview
- **QUICK_REFERENCE.md** → This file

---

**Ready to route!** 🚀

