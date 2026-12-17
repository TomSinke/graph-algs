import networkx as nx
import numpy as np

# Calculate the 'girth', i.e. length of the shortest closed loop
def graph_girth(G):
    girth = float("inf")
    for u, v in G.edges():
        # Temporarily remove edge (u, v) to find the shortest alternative path
        G_temp = G.copy()
        G_temp.remove_edge(u, v)
        try:
            length = nx.shortest_path_length(G_temp, u, v) + 1
            girth = min(girth, length)
        except nx.NetworkXNoPath:
            continue
    return girth

def calculate_general_invariants(G, explicit=False): # Explicit prints the list of all nodes and their values
    # Most general information
    print("Node count: " + str(G.number_of_nodes()))
    print("Edge count: " + str(G.number_of_edges()))
    
    # Calculate diameter of graph
    diam = nx.diameter(G)
    print("Diameter: " + str(diam))
    
    # Calculate degree distributions of graph
    degree_sequence = sorted((d for n, d in G.degree()), reverse=True)
    dmax = max(degree_sequence)
    print("Maximal degree: " + str(dmax))
    
    if explicit:
        dcounts = np.unique(degree_sequence, return_counts=True)
        dcounts_tuples = [(int(a), int(b)) for (a,b) in list(zip(dcounts[0], dcounts[1]))] # Bit stupid, but otherwise everything is np.int64 so the list is hard to read when printed
        print(dcounts_tuples)
    
    # Only works for strongly connected graphs
    girth = graph_girth(G)
    print("Girth: " + str(girth))
    
    # Calculate clustering
    clustering = nx.clustering(G)
    clust_avg = sum([v for v in clustering.values()]) / G.number_of_nodes()  # type: ignore
    clust_max = max(clustering.values()) # type: ignore
    
    print("Clustering average: " + str(clust_avg))
    print("Clustering max: " + str(clust_max))
    
    if explicit:
        print("Total clustering list:")
        print(clustering)
    
    # Calculate closeness
    closeness = nx.closeness_centrality(G)
    close_avg = sum([v for v in closeness.values()]) / G.number_of_nodes() 
    close_max = max(closeness.values())
    
    print("Closeness average: " + str(close_avg))
    print("Closeness max: " + str(close_max))
    
    if explicit: 
        print("Total closeness list:")
        print(closeness)
        
        
def calculate_clique_tree(G):
    G2 = nx.junction_tree(G)
    pos = nx.spring_layout(G2)
    return (G2, pos)