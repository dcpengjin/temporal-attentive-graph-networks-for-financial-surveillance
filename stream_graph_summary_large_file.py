import networkx as nx
import xml.etree.ElementTree as ET
import os

def hierarchical_graph_summary(graphml_path, sample_ratio=0.1):
    G = nx.read_graphml(graphml_path)
    
    summary = {
        'basic_stats': {
            'nodes': G.number_of_nodes(),
            'edges': G.number_of_edges(),
            'density': nx.density(G)
        },
        'industry_distribution': {},
        'top_nodes_by_degree': [],
        'volatility_stats': {}
    }
    
    # 行业分布摘要
    industry_counts = {}
    for node, data in G.nodes(data=True):
        industry = data.get('industry', 'Unknown')
        industry_counts[industry] = industry_counts.get(industry, 0) + 1
    summary['industry_distribution'] = industry_counts
    
    # 节点度中心性摘要
    degree_dict = dict(G.degree())
    top_nodes = sorted(degree_dict.items(), key=lambda x: x[1], reverse=True)[:10]
    summary['top_nodes_by_degree'] = [
        {'node': node, 'degree': deg, 'label': G.nodes[node].get('label', '')} 
        for node, deg in top_nodes
    ]
    
    return summary

def stream_graph_summary_large_file(graphml_path):
    """处理大文件的流式方法"""
    context = ET.iterparse(graphml_path, events=('start', 'end'))
    
    nodes_count = 0
    edges_count = 0
    industry_stats = {}
    
    for event, elem in context:
        if event == 'end':
            if elem.tag.endswith('node'):
                nodes_count += 1
                industry = elem.find('.//*[@key="d1"]')
                if industry is not None:
                    ind = industry.text
                    industry_stats[ind] = industry_stats.get(ind, 0) + 1
            elif elem.tag.endswith('edge'):
                edges_count += 1
            elem.clear()
    
    return {
        'nodes': nodes_count,
        'edges': edges_count,
        'industries': industry_stats
    }

# 运行代码并打印结果
graphml_files = [f for f in os.listdir('.') if f.endswith('.graphml')]
summaries = {}

print("=== GraphML文件摘要报告 ===")
for file in graphml_files:
    file_size = os.path.getsize(file) / (1024*1024)
    
    try:
        if file_size < 10:
            summary = hierarchical_graph_summary(file)
            method = "完整分析"
        else:
            summary = stream_graph_summary_large_file(file)
            method = "流式分析"
        
        summaries[file] = summary
        
        print(f"\n📊 {file} ({file_size:.1f}MB) - {method}")
        print(f"   节点数: {summary.get('basic_stats', summary).get('nodes', 'N/A')}")
        print(f"   边数: {summary.get('basic_stats', summary).get('edges', 'N/A')}")
        
        if 'industry_distribution' in summary:
            top_industries = sorted(summary['industry_distribution'].items(), 
                                  key=lambda x: x[1], reverse=True)[:3]
            print(f"   主要行业: {dict(top_industries)}")
            
    except Exception as e:
        print(f"❌ 处理 {file} 时出错: {e}")

# 保存结果到文件
with open('graph_summary_report.txt', 'w', encoding='utf-8') as f:
    for filename, summary in summaries.items():
        f.write(f"{filename}: {summary}\n")

print(f"\n✅ 摘要报告已保存到: graph_summary_report.txt")