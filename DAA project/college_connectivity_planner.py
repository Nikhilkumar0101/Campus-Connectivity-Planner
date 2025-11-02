import tkinter as tk
from tkinter import ttk, messagebox
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

class CollegeConnectivityPlanner:
    def __init__(self, root):
        self.root = root
        self.root.title("College Campus Connectivity Planner Using Kruskal MST")
        self.root.geometry("1200x700")

        # Initialize graph
        self.G = nx.Graph()
        self.mst_edges = []

        # Create main container
        main_frame = ttk.Frame(root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Configure grid weights
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=1)

        # Create left section (Data Insertion)
        self.create_data_section(main_frame)

        # Create right section (Graph Display)
        self.create_display_section(main_frame)

    def create_data_section(self, parent):
        """Create data insertion section"""
        data_frame = ttk.LabelFrame(parent, text="Data Insertion", padding="10")
        data_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5)

        # Node/Building inputs
        ttk.Label(data_frame, text="Building 1:", font=('Arial', 10)).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.node1_entry = ttk.Entry(data_frame, width=15, font=('Arial', 10))
        self.node1_entry.grid(row=0, column=1, pady=5, padx=5)

        ttk.Label(data_frame, text="Building 2:", font=('Arial', 10)).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.node2_entry = ttk.Entry(data_frame, width=15, font=('Arial', 10))
        self.node2_entry.grid(row=1, column=1, pady=5, padx=5)

        ttk.Label(data_frame, text="Cable Cost:", font=('Arial', 10)).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.cost_entry = ttk.Entry(data_frame, width=15, font=('Arial', 10))
        self.cost_entry.grid(row=2, column=1, pady=5, padx=5)

        # Buttons
        btn_frame = ttk.Frame(data_frame)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10)

        ttk.Button(btn_frame, text="Add Connection", 
                  command=self.add_connection).grid(row=0, column=0, padx=5, pady=5)
        ttk.Button(btn_frame, text="Delete Selected", 
                  command=self.delete_selected).grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(btn_frame, text="Delete All Data", 
                  command=self.delete_all).grid(row=1, column=0, padx=5, pady=5)
        ttk.Button(btn_frame, text="Calculate MST", 
                  command=self.calculate_mst).grid(row=1, column=1, padx=5, pady=5)

        # Connections listbox
        ttk.Label(data_frame, text="Current Connections:", font=('Arial', 10, 'bold')).grid(
            row=4, column=0, columnspan=2, sticky=tk.W, pady=(10, 5))

        # Listbox with scrollbar
        list_frame = ttk.Frame(data_frame)
        list_frame.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)

        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.connections_listbox = tk.Listbox(list_frame, height=15, width=35, 
                                              font=('Courier', 9),
                                              yscrollcommand=scrollbar.set)
        self.connections_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.connections_listbox.yview)

        # MST result label
        self.result_label = ttk.Label(data_frame, text="Total MST Cost: -", 
                                     font=('Arial', 12, 'bold'), foreground='green')
        self.result_label.grid(row=6, column=0, columnspan=2, pady=10)

    def create_display_section(self, parent):
        """Create graph display section"""
        display_frame = ttk.LabelFrame(parent, text="Graph Visualization", padding="10")
        display_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5)

        # Create matplotlib figure
        self.fig = Figure(figsize=(8, 6), dpi=100)
        self.ax = self.fig.add_subplot(111)

        # Create canvas
        self.canvas = FigureCanvasTkAgg(self.fig, master=display_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Initial empty plot
        self.draw_graph()

    def add_connection(self):
        """Add a connection between two buildings"""
        node1 = self.node1_entry.get().strip()
        node2 = self.node2_entry.get().strip()
        cost_str = self.cost_entry.get().strip()

        # Validation
        if not node1 or not node2:
            messagebox.showwarning("Input Error", "Please enter both building names!")
            return

        if node1 == node2:
            messagebox.showwarning("Input Error", "Buildings must be different!")
            return

        try:
            cost = float(cost_str)
            if cost <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Input Error", "Please enter a valid positive cost!")
            return

        # Add edge to graph
        self.G.add_edge(node1, node2, weight=cost)

        # Add to listbox
        connection_str = f"{node1} <-> {node2} : Cost {cost}"
        self.connections_listbox.insert(tk.END, connection_str)

        # Clear entries
        self.node1_entry.delete(0, tk.END)
        self.node2_entry.delete(0, tk.END)
        self.cost_entry.delete(0, tk.END)

        # Update graph display
        self.mst_edges = []  # Reset MST when new connection added
        self.draw_graph()

    def delete_selected(self):
        """Delete selected connection from listbox and graph"""
        try:
            selection = self.connections_listbox.curselection()
            if not selection:
                messagebox.showwarning("Selection Error", "Please select a connection to delete!")
                return

            # Get selected index
            index = selection[0]
            connection_text = self.connections_listbox.get(index)

            # Parse connection to get nodes
            parts = connection_text.split(" <-> ")
            node1 = parts[0].strip()
            node2_cost = parts[1].split(" : Cost ")
            node2 = node2_cost[0].strip()

            # Remove edge from graph
            if self.G.has_edge(node1, node2):
                self.G.remove_edge(node1, node2)

            # Remove isolated nodes
            if self.G.degree(node1) == 0:
                self.G.remove_node(node1)
            if self.G.degree(node2) == 0:
                self.G.remove_node(node2)

            # Remove from listbox
            self.connections_listbox.delete(index)

            # Reset MST
            self.mst_edges = []
            self.result_label.config(text="Total MST Cost: -")

            # Update graph display
            self.draw_graph()

        except Exception as e:
            messagebox.showerror("Error", f"Error deleting connection: {str(e)}")

    def delete_all(self):
        """Delete all connections"""
        confirm = messagebox.askyesno("Confirm", "Delete all connections?")
        if confirm:
            self.G.clear()
            self.connections_listbox.delete(0, tk.END)
            self.mst_edges = []
            self.result_label.config(text="Total MST Cost: -")
            self.draw_graph()

    def calculate_mst(self):
        """Calculate Minimum Spanning Tree using Kruskal's algorithm"""
        if len(self.G.nodes()) < 2:
            messagebox.showwarning("Graph Error", "Need at least 2 buildings to calculate MST!")
            return

        if not nx.is_connected(self.G):
            messagebox.showwarning("Graph Error", 
                                 "Graph is not connected! All buildings must be reachable.")
            return

        # Calculate MST using Kruskal's algorithm
        mst = nx.minimum_spanning_tree(self.G, algorithm='kruskal')
        self.mst_edges = list(mst.edges())

        # Calculate total cost
        total_cost = sum(self.G[u][v]['weight'] for u, v in self.mst_edges)

        # Update result label
        self.result_label.config(text=f"Total MST Cost: {total_cost:.2f}")

        # Update graph display
        self.draw_graph()

        # Show MST details
        mst_info = "Minimum Spanning Tree Connections:\n"
        for u, v in self.mst_edges:
            cost = self.G[u][v]['weight']
            mst_info += f"  {u} - {v}: {cost}\n"
        mst_info += f"\nTotal Cable Cost: {total_cost:.2f}"

        messagebox.showinfo("MST Calculated", mst_info)

    def draw_graph(self):
        """Draw the graph with MST highlighting"""
        self.ax.clear()

        if len(self.G.nodes()) == 0:
            self.ax.text(0.5, 0.5, 'No buildings added yet', 
                        horizontalalignment='center', 
                        verticalalignment='center',
                        transform=self.ax.transAxes,
                        fontsize=14, color='gray')
            self.ax.axis('off')
            self.canvas.draw()
            return

        # Generate layout
        pos = nx.spring_layout(self.G, k=2, iterations=50, seed=42)

        # Draw nodes (buildings) - lightblue color
        nx.draw_networkx_nodes(self.G, pos, 
                              node_color='lightblue',
                              node_size=800,
                              edgecolors='black',
                              linewidths=2,
                              ax=self.ax)

        # Draw node labels with larger font
        nx.draw_networkx_labels(self.G, pos,
                               font_size=12,
                               font_weight='bold',
                               font_family='sans-serif',
                               ax=self.ax)

        # Separate MST edges and non-MST edges
        mst_edge_set = set(self.mst_edges) | set((v, u) for u, v in self.mst_edges)

        # Draw MST edges in green
        if self.mst_edges:
            nx.draw_networkx_edges(self.G, pos,
                                  edgelist=self.mst_edges,
                                  edge_color='green',
                                  width=4,
                                  ax=self.ax)

        # Draw non-MST edges in gray
        non_mst_edges = [(u, v) for u, v in self.G.edges() 
                        if (u, v) not in mst_edge_set and (v, u) not in mst_edge_set]

        if non_mst_edges:
            nx.draw_networkx_edges(self.G, pos,
                                  edgelist=non_mst_edges,
                                  edge_color='gray',
                                  width=2,
                                  style='dashed',
                                  alpha=0.5,
                                  ax=self.ax)

        # Draw edge labels (costs) with larger font
        edge_labels = nx.get_edge_attributes(self.G, 'weight')
        nx.draw_networkx_edge_labels(self.G, pos,
                                    edge_labels=edge_labels,
                                    font_size=11,
                                    font_weight='bold',
                                    font_color='red',
                                    ax=self.ax)

        self.ax.set_title("College Campus Network\n(Green: MST edges, Gray: Other edges)", 
                         fontsize=14, fontweight='bold')
        self.ax.axis('off')
        self.canvas.draw()

# Main application
if __name__ == "__main__":
    root = tk.Tk()
    app = CollegeConnectivityPlanner(root)
    root.mainloop()
