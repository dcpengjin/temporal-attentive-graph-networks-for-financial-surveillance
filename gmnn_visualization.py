import os
import networkx as nx
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation
import xml.etree.ElementTree as ET
from sklearn.preprocessing import MinMaxScaler

class GMNN_Visualizer:
    def __init__(self, graphml_path):
        self.graph = nx.Graph()
        self.time_steps = []
        self.load_graphml(graphml_path)
        self.prepare_simulation_data()
        
    def load_graphml(self, path):
        """解析graphml文件结构"""
        if not os.path.exists(path):
            raise FileNotFoundError(f"GraphML file not found: {path}")
            
        try:
            tree = ET.parse(path)
            root = tree.getroot()
            
            if len(root.findall(".//node")) == 0:
                raise ValueError("No nodes found in GraphML file")
        except ET.ParseError as e:
            raise ValueError(f"Invalid GraphML file format: {str(e)}")
        except Exception as e:
            raise ValueError(f"Error parsing GraphML file: {str(e)}")
        
        # 解析节点
        for node in root.findall(".//node"):
            node_id = node.get('id')
            label = node.find("./data[@key='d0']").text
            industry = node.find("./data[@key='d1']").text
            volatility = float(node.find("./data[@key='d2']").text)
            
            self.graph.add_node(node_id, 
                              label=label,
                              industry=industry,
                              volatility=volatility)
        
        # 解析边
        for edge in root.findall(".//edge"):
            source = edge.get('source')
            target = edge.get('target')
            weight = float(edge.find("./data[@key='d3']").text)
            time = int(edge.find("./data[@key='d4']").text)
            
            self.graph.add_edge(source, target,
                              weight=weight,
                              time=time)
            if time not in self.time_steps:
                self.time_steps.append(time)
        self.time_steps.sort()

    def prepare_simulation_data(self):
        """准备模拟预测数据"""
        # 模拟节点隐藏状态
        for node in self.graph.nodes:
            self.graph.nodes[node]['hidden_state'] = np.random.rand(16)
        
        # 模拟边预测概率
        for u, v in self.graph.edges:
            self.graph.edges[u, v]['pred_prob'] = np.random.rand()

    def visualize_spatial_convolution(self):
        """时空卷积过程可视化"""
        if len(self.graph.nodes) == 0:
            raise ValueError("No nodes available for visualization")
            
        plt.figure(figsize=(14, 6))
        
        # 原始特征
        plt.subplot(121)
        pos = nx.spring_layout(self.graph)
        nx.draw(self.graph, pos, node_size=50)
        plt.title("Original Network Structure")
        
        # 卷积后特征
        plt.subplot(122)
        hidden_states = np.array([self.graph.nodes[n]['hidden_state'] 
                                for n in self.graph.nodes])
        plt.imshow(hidden_states, cmap='viridis')
        plt.colorbar(label='Hidden State Value')
        plt.title("Node Hidden States After Convolution")
        plt.xlabel("Feature Dimension")
        plt.ylabel("Node Index")
        
        plt.tight_layout()
        plt.savefig('spatial_convolution.png')
        plt.show()

    def visualize_edge_prediction(self):
        """边预测概率可视化"""
        plt.figure(figsize=(12, 8))
        
        # 创建边概率矩阵
        nodes = list(self.graph.nodes)
        prob_matrix = np.zeros((len(nodes), len(nodes)))
        
        for i, u in enumerate(nodes):
            for j, v in enumerate(nodes):
                if self.graph.has_edge(u, v):
                    prob_matrix[i,j] = self.graph.edges[u,v]['pred_prob']
        
        # 绘制热力图
        plt.imshow(prob_matrix, cmap='YlOrRd')
        plt.colorbar(label='Edge Existence Probability')
        plt.title("Edge Prediction Probability Matrix")
        plt.xlabel("Node Index")
        plt.ylabel("Node Index")
        
        # 标注部分节点
        tick_step = max(1, len(nodes)//10)
        plt.xticks(np.arange(0, len(nodes), tick_step), 
                  [nodes[i] for i in range(0, len(nodes), tick_step)], 
                  rotation=45)
        plt.yticks(np.arange(0, len(nodes), tick_step), 
                  [nodes[i] for i in range(0, len(nodes), tick_step)])
        
        plt.savefig('edge_prediction.png')
        plt.show()

    def animate_network_evolution(self):
        """网络动态演变动画"""
        fig, ax = plt.subplots(figsize=(10, 8))
        pos = nx.spring_layout(self.graph)
        
        def update(frame):
            ax.clear()
            # 模拟随时间变化的预测概率
            for u, v in self.graph.edges:
                self.graph.edges[u, v]['pred_prob'] = np.clip(
                    self.graph.edges[u, v]['pred_prob'] + np.random.normal(0, 0.1), 0, 1)
            
            # 绘制网络
            edge_colors = [self.graph.edges[u, v]['pred_prob'] 
                          for u, v in self.graph.edges]
            nodes = nx.draw_networkx_nodes(self.graph, pos, node_size=50,
                                         node_color='skyblue', ax=ax)
            edges = nx.draw_networkx_edges(self.graph, pos, width=1.5,
                                         edge_color=edge_colors,
                                         edge_cmap=plt.cm.YlOrRd,
                                         edge_vmin=0, edge_vmax=1, ax=ax)
            
            plt.colorbar(edges, label='Edge Probability')
            ax.set_title(f"Network Evolution - Step {frame}")
            return nodes, edges
        
        ani = FuncAnimation(fig, update, frames=10, interval=500, blit=False)
        ani.save('network_evolution.gif', writer='pillow', fps=2)
        plt.close()

# 使用示例
if __name__ == "__main__":
    visualizer = GMNN_Visualizer("stock_network_2024.graphml")
    visualizer.visualize_spatial_convolution()
    visualizer.visualize_edge_prediction()
    visualizer.animate_network_evolution()
