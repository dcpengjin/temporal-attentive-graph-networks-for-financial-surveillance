import networkx as nx
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from collections import Counter

def explore_edge_weights(graphml_path):
    """Comprehensive exploration of edge weights in graphml file"""
    print(f"Loading file: {graphml_path}")
    
    # Load graph
    G = nx.read_graphml(graphml_path)
    
    print(f"\n=== Basic Network Information ===")
    print(f"Number of nodes: {G.number_of_nodes()}")
    print(f"Number of edges: {G.number_of_edges()}")
    
    # Extract all edge weights
    weights = []
    edge_data = []
    
    print(f"\n=== Edge Weight Analysis ===")
    for u, v, data in G.edges(data=True):
        if 'weight' in data:
            weight = data['weight']
            weights.append(weight)
            edge_data.append({
                'source': u,
                'target': v,
                'weight': weight,
                'time': data.get('time', 'N/A'),
                'label': data.get('label', 'N/A')
            })
    
    if not weights:
        print("❌ No weight information found!")
        return
    
    weights = np.array(weights)
    
    print(f"Number of weighted edges: {len(weights)}")
    print(f"Weight range: {weights.min():.6f} ~ {weights.max():.6f}")
    print(f"Average weight: {weights.mean():.6f}")
    print(f"Weight median: {np.median(weights):.6f}")
    print(f"Weight standard deviation: {weights.std():.6f}")
    
    # Weight distribution statistics
    print(f"\n=== Weight Distribution Statistics ===")
    percentiles = [0, 10, 25, 50, 75, 90, 100]
    for p in percentiles:
        print(f"{p}% percentile: {np.percentile(weights, p):.6f}")
    
    # Analyze weights by time
    time_weights = {}
    for edge in edge_data:
        time = edge['time']
        if time not in time_weights:
            time_weights[time] = []
        time_weights[time].append(edge['weight'])
    
    print(f"\n=== Weight Statistics by Time Group ===")
    for time in sorted(time_weights.keys()):
        w_array = np.array(time_weights[time])
        print(f"Time {time}: edges={len(w_array)}, avg_weight={w_array.mean():.6f}, weight_range=[{w_array.min():.6f}, {w_array.max():.6f}]")
    
    # Find edges with maximum and minimum weights
    sorted_edges = sorted(edge_data, key=lambda x: x['weight'], reverse=True)
    
    print(f"\n=== Top 10 Edges by Weight ===")
    for i, edge in enumerate(sorted_edges[:10]):
        print(f"{i+1}. {edge['source']} -> {edge['target']}: weight={edge['weight']:.6f}, time={edge['time']}")
    
    print(f"\n=== Bottom 10 Edges by Weight ===")
    for i, edge in enumerate(sorted_edges[-10:]):
        print(f"{i+1}. {edge['source']} -> {edge['target']}: weight={edge['weight']:.6f}, time={edge['time']}")
    
    # Create weight distribution histogram
    plt.figure(figsize=(12, 8))
    
    plt.subplot(2, 2, 1)
    plt.hist(weights, bins=50, alpha=0.7, color='skyblue', edgecolor='black')
    plt.title('Weight Distribution Histogram')
    plt.xlabel('Weight Value')
    plt.ylabel('Frequency')
    
    plt.subplot(2, 2, 2)
    plt.boxplot(weights)
    plt.title('Weight Box Plot')
    plt.ylabel('Weight Value')
    
    plt.subplot(2, 2, 3)
    times = sorted(time_weights.keys())
    avg_weights = [np.mean(time_weights[t]) for t in times]
    plt.plot(times, avg_weights, 'o-', linewidth=2, markersize=8)
    plt.title('Average Weight Change Over Time')
    plt.xlabel('Time')
    plt.ylabel('Average Weight')
    plt.grid(True, alpha=0.3)
    
    plt.subplot(2, 2, 4)
    plt.hist(np.log10(weights), bins=50, alpha=0.7, color='lightcoral', edgecolor='black')
    plt.title('Log Weight Distribution Histogram')
    plt.xlabel('log10(Weight Value)')
    plt.ylabel('Frequency')
    
    plt.tight_layout()
    plt.savefig('edge_weights_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # Save detailed data
    df = pd.DataFrame(edge_data)
    df.to_csv('edge_weights_detailed.csv', index=False, encoding='utf-8')
    
    print(f"\n=== Results Saved ===")
    print(f"✅ Analysis chart saved: edge_weights_analysis.png")
    print(f"✅ Detailed data saved: edge_weights_detailed.csv")
    
    return {
        'weights': weights,
        'edge_data': edge_data,
        'time_weights': time_weights
    }

# Run analysis
if __name__ == "__main__":
    results = explore_edge_weights('combined_stock_network_pruned.graphml')