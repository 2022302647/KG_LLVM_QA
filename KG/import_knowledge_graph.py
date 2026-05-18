# -*- coding: utf-8 -*-
"""
导入《数据结构——用C语言描述》知识图谱到Neo4j数据库
"""
import json
from kg_operations import KGOperations
from batch_operations import batch_add_nodes, batch_add_relationships

# Neo4j连接信息
URI = "bolt://localhost:7687"
USER = "neo4j"
PASSWORD = "685464mjh"

def import_knowledge_graph():
    """导入知识图谱数据"""
    print("开始导入知识图谱数据...")
    
    # 读取JSON文件
    try:
        with open('data_structures_knowledge_graph.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print("错误：找不到data_structures_knowledge_graph.json文件")
        return
    except json.JSONDecodeError:
        print("错误：JSON文件格式错误")
        return
    
    # 连接到Neo4j
    kg = KGOperations(URI, USER, PASSWORD)
    
    try:
        # 导入节点
        print("导入节点...")
        nodes = data.get('nodes', [])
        
        # 按标签分组节点
        nodes_by_label = {}
        for node in nodes:
            label = node['label']
            if label not in nodes_by_label:
                nodes_by_label[label] = []
            nodes_by_label[label].append(node['properties'])
        
        # 批量添加节点
        for label, properties_list in nodes_by_label.items():
            print(f"添加{label}标签的节点，共{len(properties_list)}个")
            batch_add_nodes(kg, label, properties_list)
        
        # 导入关系
        print("导入关系...")
        relationships = data.get('relationships', [])
        batch_add_relationships(kg, relationships)
        
        print("知识图谱导入完成！")
        
    except Exception as e:
        print(f"导入过程中出现错误：{str(e)}")
    finally:
        kg.close()

if __name__ == "__main__":
    import_knowledge_graph()
