import sys
import networkx as nx
import matplotlib.pyplot as plt

from cdet.girvan_newman import apply_girvan_newman
from cdet.invariants import calculate_clique_tree, calculate_general_invariants
from cdet.louvains import apply_louvains
from cdet.spectral_clustering import spectral_clustering
from cdet.parser import keep_largest_component, load_graph_json, parse_girvan_newman, parse_spectral_clustering

COLORS = \
    ["blue",
     "red",
     "green",
     "cyan",
     "magenta",
     "yellow",
     "black",
     "white",
     "gray",
     "orange",
     "purple",
     "pink",
     "brown",
     "lime",
     "navy",
     "teal",
     "olive",
     "maroon",
     "gold",
     "silver"]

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
    G = load_graph_json("./graphs/grh_first_100_lines_graph.json", include_edges=True, directed=False)
    G = keep_largest_component(G, directed=False)
    pos = nx.spring_layout(G)
    
    # Calculate some general graph invariants
    calculate_general_invariants(G)
    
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
  