import json
import sys
import networkx as nx
import matplotlib.pyplot as plt

from cdet.girvan_newman import apply_girvan_newman
from cdet.louvains import apply_louvains
from cdet.spectral_clustering import spectral_clustering

# Probably very slow method for loading json graph as networkx graph
def load_graph_json(path, directed=False):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    name_to_id = {item["name"]: i for i, item in enumerate(data)}

    G = nx.DiGraph() if directed else nx.Graph()

    # Add all declared nodes, including any with no edges.
    G.add_nodes_from((name_to_id[item["name"]], {"name": item["name"]})
        for item in data
    )

    # # Add edges in one pass.
    # G.add_edges_from(
    #     (item["name"], neighbor)
    #     for item in data
    #     for neighbor in item.get("edges", [])
    # )
    
    def get_id(name):
        if name not in name_to_id:
            node_id = len(name_to_id)
            name_to_id[name] = node_id
            G.add_node(node_id, name=name)
        return name_to_id[name]

    for item in data:
        source = get_id(item["name"])
        for neighbor in item.get("edges", []):
            target = get_id(neighbor)
            G.add_edge(source, target)

    return G


# Helper function used to take only the first 'total_lines' of a json file. This way we can use part of GRH
def strip_graph_json_till_line(total_lines):
    result = ""
    with open('./graphs/grh_graph_raw.json', 'r', encoding="utf-8") as file:
        i = 0
        for line in file:
            result += line
            i += 1
            
            if i >= total_lines:
                break
    result += "]\n"
            
    filename = "./graphs/grh_first_" + str(total_lines) + "_lines_graph.json"
    file1 = open(filename, 'w', encoding="utf-8")
    file1.writelines(result)
    file1.close()
    
def keep_largest_component(G, directed=False):
    largest = None 
    if directed:
        largest = max(nx.weakly_connected_components(G), key=len, default=set())
    else: 
        largest = max(nx.connected_components(G), key=len, default=set())
        
    H = G.subgraph(largest).copy()
    
    # Map old IDs to consecutive IDs: 0, 1, ..., len(H)-1.
    old_to_new = {old_id: new_id for new_id, old_id in enumerate(H.nodes)}
    H = nx.relabel_nodes(H, old_to_new, copy=True)
    
    return H

def parse_spectral_clustering(args):
    # Parse k
    k = 5
    if len(args) >= 4 and args[2] == "-k":
            k = int(args[3])
    else: 
        print("No value for k given, defaulted to 5")
    
    # Parse lap type
    laplacian_type = "unnormalized"
    if len(args) >= 6 and args[4] == "-lap":
        print("Laplacian type set to " + args[5])
        laplacian_type = args[5]
    else:
        print("Laplacian type defaulted to unnormalized")
    return (k, laplacian_type)

def parse_girvan_newman(args):
    # Parse k
    k = 3
    if len(args) >= 4 and args[2] == "-k":
            k = int(args[3])
    else: 
        print("No value for k given, defaulted to 3")

    return k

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

def main():
    args = sys.argv[1:]
    
    # Read graph and take only the largest irreducible component
    G = load_graph_json("./graphs/grh_first_100_lines_graph.json", directed=False)
    G = keep_largest_component(G, directed=False)
    pos = nx.spring_layout(G)
    
    labels_dict = None
    # Check which algorithm to use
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
    else:
        # keep labels_dict = None to get the original graph back
        print("No algorithm given, just visualizing graph")
        pass
    
    visualize_graph(G, pos, labels_dict=labels_dict, colors=COLORS, node_size=10, edge_alpha=0.1, labels=False)
    plt.show()
    
    plt.close("all")

if __name__ == "__main__":
 	main()
