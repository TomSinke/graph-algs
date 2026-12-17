import sys
import networkx as nx
import matplotlib.pyplot as plt

from cdet.girvan_newman import apply_girvan_newman
from cdet.invariants import calculate_clique_tree, calculate_general_invariants
from cdet.louvains import apply_louvains
from cdet.spectral_clustering import spectral_clustering
from cdet.parser import keep_largest_component, load_graph_json, parse_girvan_newman, parse_spectral_clustering

# COLORS = \
#     ["blue",
#      "red",
#      "green",
#      "cyan",
#      "magenta",
#      "yellow",
#      "black",
#      "white",
#      "gray",
#      "orange",
#      "purple",
#      "pink",
#      "brown",
#      "lime",
#      "navy",
#      "teal",
#      "olive",
#      "maroon",
#      "gold",
#      "silver"]
    
COLORS = [
    "#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00",
    "#56B4E9", "#F0E442", "#000000", "#332288", "#88CCEE",
    "#44AA99", "#117733", "#999933", "#DDCC77", "#CC6677",
    "#882255", "#AA4499", "#661100", "#6699CC", "#4477AA",
    "#EE6677", "#228833", "#CCBB44", "#66CCEE", "#AA3377",
    "#666666", "#1B9E77", "#D95F02", "#7570B3", "#E7298A",
    "#66A61E", "#E6AB02", "#A6761D", "#A6CEE3", "#1F78B4",
    "#B2DF8A", "#33A02C", "#FB9A99", "#E31A1C", "#FDBF6F",
    "#FF7F00", "#CAB2D6", "#6A3D9A", "#B15928", "#8DD3C7",
    "#BEBADA", "#FB8072", "#80B1D3", "#F4A582", "#92C5DE",
]

def visualize_graph(G, pos, labels_dict=None, colors=None, node_size=100, edge_alpha=0.1, labels=False):
	# Draw nodes
	if labels_dict is not None and colors is not None:
		for k, v in labels_dict.items():

			nx.draw_networkx_nodes(G, 
				pos,
				nodelist=v,
				node_color=colors[k],
				node_size=node_size
			)
	else:
		nx.draw_networkx_nodes(G, pos, node_size=node_size) 
		
	# Add labels
	if labels:
		nx.draw_networkx_labels(G, pos)

	# Draw edges
	nx.draw_networkx_edges(G, pos, width=1.0, alpha=edge_alpha)

def main():
    args = sys.argv[1:]
    
    # Read graph and take only the largest irreducible component
    G = load_graph_json("./graphs/Logic_graph.json", include_edges=True, directed=False)
    G = keep_largest_component(G, directed=False)
    pos = nx.spring_layout(G)
    
    # Check which algorithm to use
    labels_dict = None
    if len(args) >= 2 and args[0] == "-alg":
        if args[1] == "spectral":
            print("Applying spectral clustering")
            (k, laplacian_type) = parse_spectral_clustering(args)
            labels_dict = spectral_clustering(G, k, laplacian_type)
        
        elif args[1] == "louvains":
            print("Applying louvains method")
            labels_dict = apply_louvains(G)
            
        elif args[1] == "girvan_newman":
            print("Applying Girvan-Newman")
            k = parse_girvan_newman(args)
            labels_dict = apply_girvan_newman(G, k, COLORS)
            
        elif args[1] == "cliques":
            print("Finding graph of cliques")
            # Overwrite G and pos
            (G, pos) = calculate_clique_tree(G)
            
        elif args[1] == "invariants":
            # Calculate some general graph invariants
            calculate_general_invariants(G)
            
        else:
            # keep labels_dict = None to get the original graph back
            print("No algorithm given, just visualizing graph")
            pass
    else:
        # keep labels_dict = None to get the original graph back
        print("No algorithm given, just visualizing graph")
        pass

    visualize_graph(G, pos, labels_dict=labels_dict, colors=COLORS, node_size=10, edge_alpha=0.1, labels=False)
    plt.show()
    
    plt.close("all")

if __name__ == "__main__":
 	main()
  