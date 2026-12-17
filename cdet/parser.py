import json
import networkx as nx

# Probably very slow method for loading json graph as networkx graph
def load_graph_json(path, include_edges, directed=False):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    name_to_id = {item["name"]: i for i, item in enumerate(data)}

    G = nx.DiGraph() if directed else nx.Graph()

    # Add all declared nodes, including any with no edges.
    G.add_nodes_from((name_to_id[item["name"]], {"name": item["name"]})
        for item in data
    )

    def get_id(name):
        if name not in name_to_id:
            node_id = len(name_to_id)
            name_to_id[name] = node_id
            G.add_node(node_id, name=name)
        return name_to_id[name]

    for item in data:
        source = get_id(item["name"])
        for neighbor in item.get("edges", []):
            if (not include_edges) and neighbor not in name_to_id:
                continue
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

#############
# 
# PARSE INPUT FOR DIFFERENT ALGORITHMS
#
#############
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