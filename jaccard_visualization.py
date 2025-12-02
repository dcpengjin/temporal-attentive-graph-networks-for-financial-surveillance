import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

# 准备数据
data = {
    '事件': ['2020年疫情冲击', '2023年硅谷银行倒闭', '2025年关税冲击'],
    'Jaccard_前': [0.62, 0.58, 0.65],
    'Jaccard_后': [0.31, 0.34, 0.28],
    '变化幅度': [-0.31, -0.24, -0.37]
}
df = pd.DataFrame(data)

# 创建画布
plt.figure(figsize=(12, 6))

# 子图1：Jaccard相似度变化
plt.subplot(1, 2, 1)
sns.barplot(x='事件', y='变化幅度', data=df, palette='Reds')
plt.title('Jaccard相似度变化幅度')
plt.xticks(rotation=15)
plt.ylabel('变化值')

# 子图2：前后对比
plt.subplot(1, 2, 2)
df_melted = df.melt(id_vars='事件', value_vars=['Jaccard_前', 'Jaccard_后'], 
                   var_name='时期', value_name='Jaccard值')
sns.lineplot(x='事件', y='Jaccard值', hue='时期', data=df_melted, 
             marker='o', markersize=8)
plt.title('Jaccard相似度前后对比')
plt.xticks(rotation=15)

plt.tight_layout()
plt.savefig('jaccard_analysis.png', dpi=300)
plt.show()
