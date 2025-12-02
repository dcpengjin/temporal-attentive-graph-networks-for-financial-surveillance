import networkx as nx
import pygame
import sys
import math
import imageio
from pygame.locals import *

# 初始化pygame
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("供应链网络动态可视化")
clock = pygame.time.Clock()
FONT = pygame.font.SysFont('Microsoft YaHei', 14)

# 颜色定义
WHITE = (255, 255, 255)
BLUE = (100, 100, 255)
RED = (255, 100, 100)
GREEN = (100, 255, 100)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)

# 创建有向图表示供应链网络
supply_chain = nx.DiGraph()

# 添加节点（分三层：上游、中游、下游）
supply_chain.add_node("TSM", layer=0, volatility=0.1)  # 台积电(上游)
supply_chain.add_node("AAPL", layer=1, volatility=0.1)  # 苹果(中游)
supply_chain.add_node("SSNLF", layer=1, volatility=0.1)  # 三星(中游) 
supply_chain.add_node("DELL", layer=2, volatility=0.1)  # 戴尔(下游)
supply_chain.add_node("HPQ", layer=2, volatility=0.1)  # 惠普(下游)

# 添加边表示供应链关系
supply_chain.add_edge("TSM", "AAPL", weight=1.0)
supply_chain.add_edge("TSM", "SSNLF", weight=1.0)
supply_chain.add_edge("AAPL", "DELL", weight=1.0)
supply_chain.add_edge("AAPL", "HPQ", weight=1.0)
supply_chain.add_edge("SSNLF", "DELL", weight=1.0)
supply_chain.add_edge("SSNLF", "HPQ", weight=1.0)

# 计算节点位置
def calculate_positions():
    pos = {}
    layer_counts = {0:0, 1:0, 2:0}
    for node in supply_chain.nodes():
        layer = supply_chain.nodes[node]['layer']
        pos[node] = (WIDTH//4 * (layer + 1), 
                    HEIGHT//4 + layer_counts[layer] * HEIGHT//3)
        layer_counts[layer] += 1
    return pos

# 绘制网络
def draw_network(pos):
    screen.fill(WHITE)
    
    # 绘制边
    for u, v, data in supply_chain.edges(data=True):
        start_pos = pos[u]
        end_pos = pos[v]
        thickness = int(data['weight'] * 3)
        pygame.draw.line(screen, GRAY, start_pos, end_pos, thickness)
    
    # 绘制节点
    for node in supply_chain.nodes():
        x, y = pos[node]
        volatility = supply_chain.nodes[node]['volatility']
        # 节点大小在20-50之间变化
        radius = 35 + int(15 * math.sin(pygame.time.get_ticks()/1000))
        # 颜色在红黄之间变化
        color = (min(255, 200 + int(55 * math.sin(pygame.time.get_ticks()/800))), 
                 min(255, 200 + int(55 * math.sin(pygame.time.get_ticks()/1000))), 
                 100)
        
        pygame.draw.circle(screen, color, (x, y), radius)
        text = FONT.render(node, True, BLACK)
        screen.blit(text, (x - text.get_width()//2, y - 10))
        
        # 显示波动率
        vol_text = FONT.render(f"{volatility:.2f}", True, BLACK)
        screen.blit(vol_text, (x - vol_text.get_width()//2, y + 15))

    # 显示标题
    title = FONT.render("供应链网络动态可视化 (按空格键暂停/继续)", True, BLACK)
    screen.blit(title, (WIDTH//2 - title.get_width()//2, 20))

# 模拟网络变化
def simulate_changes():
    # 使用时间作为参数实现循环变化
    current_time = pygame.time.get_ticks() / 1000  # 获取秒数
    
    # 上游波动率在0.1-0.3之间循环变化
    supply_chain.nodes["TSM"]["volatility"] = 0.2 + 0.1 * math.sin(current_time)
    print(f"台积电(TSM)当前波动率: {supply_chain.nodes['TSM']['volatility']:.2f}")

    # 中游边权重在1.0-1.5之间循环变化
    for u, v in supply_chain.edges():
        if u == "TSM":  # 只影响从台积电出发的边
            supply_chain.edges[u, v]["weight"] = 1.25 + 0.25 * math.sin(current_time + 1)
            print(f"边 {u}-{v} 当前权重: {supply_chain.edges[u, v]['weight']:.2f}")

    # 下游波动率在0.1-0.25之间循环变化
    for node in ["DELL", "HPQ"]:
        supply_chain.nodes[node]["volatility"] = 0.175 + 0.075 * math.sin(current_time + 2)
        print(f"{node}当前波动率: {supply_chain.nodes[node]['volatility']:.2f}")

# 主循环
def main():
    running = True
    paused = False
    pos = calculate_positions()
    frames = []  # 存储动画帧
    frame_count = 0
    max_frames = 20  # 10秒动画，每秒2帧
    
    while running:
        for event in pygame.event.get():
            if event.type == QUIT:
                running = False
            elif event.type == KEYDOWN:
                if event.key == K_SPACE:
                    paused = not paused
        
        if not paused:
            simulate_changes()
            pos = calculate_positions()  # 重新计算位置
        
        draw_network(pos)
        pygame.display.flip()
        
        # 捕获当前帧
        if frame_count < max_frames:
            data = pygame.surfarray.array3d(screen)
            frames.append(data)
            frame_count += 1
        
        clock.tick(2)  # 每秒2帧
    
    pygame.quit()
    
    # 保存GIF动画
    if frames:
        print("正在生成GIF动画...")
        with imageio.get_writer('supply_chain_animation.gif', mode='I', duration=0.5) as writer:
            for frame in frames:
                writer.append_data(frame)
        print("GIF动画已保存为 supply_chain_animation.gif")
    
    sys.exit()

if __name__ == "__main__":
    main()
