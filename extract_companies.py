import xml.etree.ElementTree as ET
import csv

def extract_companies(input_graphml, output_csv):
    try:
        # 注册命名空间
        ET.register_namespace('', "http://graphml.graphdrawing.org/xmlns")
        tree = ET.parse(input_graphml)
        root = tree.getroot()
        
        companies = set()
        
        # 使用带命名空间的查找
        for node in root.findall('.//{http://graphml.graphdrawing.org/xmlns}node'):
            company = node.find("{http://graphml.graphdrawing.org/xmlns}data[@key='d0']")
            if company is not None and company.text:
                companies.add(company.text.strip())
        
        print(f"找到 {len(companies)} 家公司")
        
        with open(output_csv, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow(['公司名称'])
            for company in sorted(companies):
                writer.writerow([company])
                
    except Exception as e:
        print(f"处理出错: {str(e)}")
        raise

if __name__ == '__main__':
    extract_companies('combined_stock_network_pruned.graphml', '公司.csv')
