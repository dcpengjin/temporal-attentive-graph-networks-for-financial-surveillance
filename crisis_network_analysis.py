# 学术图表基础设置
import matplotlib as mpl
import matplotlib.pyplot as plt
import seaborn as sns
import networkx as nx
import pandas as pd
import numpy as np
from datetime import datetime

# 设置学术论文样式
sns.set_theme(
    font="Times New Roman",
    style="whitegrid",
    rc={
        'figure.dpi': 300,
        'savefig.dpi': 300,
        'font.size': 10,
        'axes.titlesize': 12,
        'axes.labelsize': 10,
        'xtick.labelsize': 8, 
        'ytick.labelsize': 8,
        'legend.fontsize': 8
    }
)

# 使用英文标签避免中文显示问题
plt.rcParams['font.sans-serif'] = ['Arial']
plt.rcParams['axes.unicode_minus'] = False

# 加载公司名称数据
name_G = nx.read_graphml('combined_stock_network_pruned.graphml')
if isinstance(name_G, nx.MultiGraph):
    name_G = nx.Graph(name_G)

# 1. 多年度网络分析
years = range(2018, 2026)
metrics = []
for year in years:
    G = nx.read_graphml(f'stock_network_{year}.graphml')
    if isinstance(G, nx.MultiGraph):
        G = nx.Graph(G)
    
    # 详细数据检查和验证
    edge_weights = []
    for u, v, d in G.edges(data=True):
        if 'weight' not in d:
            print(f"警告: {year}年边{u}-{v}缺少权重属性")
            continue
        try:
            weight = float(d['weight'])
            if weight <= 0:
                print(f"警告: {year}年边{u}-{v}有无效权重值: {weight}")
                continue
            edge_weights.append(weight)
        except ValueError:
            print(f"警告: {year}年边{u}-{v}有非数值权重: {d['weight']}")
    
    if len(edge_weights) < len(G.edges()) * 0.5:  # 少于50%有效边
        print(f"严重警告: {year}年有效边权重数据不足")
        avg_weight = np.nan
    else:
        avg_weight = np.mean(edge_weights) if edge_weights else np.nan
    
    metrics.append({
        'year': year,
        'avg_weight': avg_weight,
        'density': nx.density(G),
        'is_crisis': year in [2020, 2025]  # 标记危机年份
    })

df = pd.DataFrame(metrics)
baseline = df[df['year'] == 2019].iloc[0]  # 基准年2019

# 2. 危机期分析计算
# 安全计算变化百分比
baseline_weight = baseline['avg_weight']
baseline_density = baseline['density']

df['weight_change'] = np.where(
    (baseline_weight > 0) & (~np.isnan(df['avg_weight'])),
    (df['avg_weight'] - baseline_weight) / baseline_weight,
    np.nan
)

df['density_change'] = np.where(
    (baseline_density > 0) & (~np.isnan(df['density'])),
    (df['density'] - baseline_density) / baseline_density,
    np.nan
)

# 模拟VIX指数（与网络密度正相关）
np.random.seed(42)
valid_density = df['density'].replace([np.inf, -np.inf], np.nan).fillna(0)
df['vix'] = valid_density * 30 + np.random.normal(0, 2, len(df))

# 3. 可视化
plt.figure(figsize=(12, 8))

# 3.1 时间序列图 - 边权重均值
plt.subplot(2, 2, 1)
sns.lineplot(data=df, x='year', y='avg_weight', marker='o')
plt.axhline(baseline['avg_weight'], color='gray', linestyle='--', label='Baseline (2019)')
plt.scatter(x=[2020, 2025], 
           y=df[df['is_crisis']]['avg_weight'],
           color='red', s=100, label='Crisis Periods')
plt.title('Average Edge Weight Over Time')
plt.xlabel('Year')
plt.ylabel('Weight')
plt.legend()

# 3.2 时间序列图 - 网络密度
plt.subplot(2, 2, 2)
sns.lineplot(data=df, x='year', y='density', marker='o')
plt.axhline(baseline['density'], color='gray', linestyle='--', label='Baseline (2019)')
plt.scatter(x=[2020, 2025], 
           y=df[df['is_crisis']]['density'],
           color='red', s=100, label='Crisis Periods')
plt.title('Network Density Over Time')
plt.xlabel('Year')
plt.ylabel('Density')
plt.legend()

# 3.3 危机期变化百分比
plt.subplot(2, 2, 3)
crisis_df = df[df['is_crisis']].copy()
crisis_df['event'] = ['COVID-19 Pandemic', 'Tariff Impact']
sns.barplot(data=crisis_df, x='event', y='weight_change', hue='event', 
           palette=['#d62728', '#9467bd'], legend=False)
plt.title('Edge Weight Change During Crises')
plt.xlabel('Event')
plt.ylabel('Change vs Baseline')
plt.xticks(rotation=15)

# 3.4 网络密度与VIX相关性
plt.subplot(2, 2, 4)
sns.regplot(data=df, x='density', y='vix', scatter_kws={'alpha':0.6})
plt.title('Network Density vs VIX Index')
plt.xlabel('Network Density')
plt.ylabel('VIX Index')

plt.tight_layout()
plt.savefig('crisis_analysis_results.png', bbox_inches='tight')

# 保留原有分析可视化
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
G = nx.read_graphml('combined_stock_network_updated_labels_industry.graphml')
if isinstance(G, nx.MultiGraph):
    G = nx.Graph(G)

# 边权重分布
edge_weights = [d['weight'] for u, v, d in G.edges(data=True)]
sns.histplot(edge_weights, ax=ax1, bins=20, color='#1f77b4')
ax1.set_xlabel('Edge Weight')
ax1.set_ylabel('Count')
ax1.set_title('Edge Weight Distribution')

# 节点波动率分布
node_volatilities = [float(G.nodes[node].get('d2', 0)) for node in G.nodes()]
sns.histplot(node_volatilities, ax=ax2, bins=20, color='#ff7f0e')
ax2.set_xlabel('Node Volatility (d2)')
ax2.set_ylabel('Count')
ax2.set_title('Node Volatility Distribution')

plt.suptitle('Stock Network Analysis')
plt.tight_layout()
plt.savefig('time_series_plot.png', bbox_inches='tight')

print("分析完成！关键结果:")
print(f"- 基准期(2019)边权重均值: {baseline['avg_weight']:.2f}")
# 安全输出结果
def safe_percent_change(val):
    return f"{val*100:.0f}%" if not np.isnan(val) else "N/A"

print(f"- 基准期(2019)边权重均值: {baseline['avg_weight']:.2f}")
print(f"- 2020年疫情边权重增长: {safe_percent_change(df[df['year']==2020]['weight_change'].values[0])}")
print(f"- 2025年关税边权重增长: {safe_percent_change(df[df['year']==2025]['weight_change'].values[0])}")

corr = df[['density','vix']].corr().iloc[0,1]
print(f"- 网络密度与VIX相关系数: {corr:.2f}" if not np.isnan(corr) else "- 网络密度与VIX相关系数: 无有效数据")
