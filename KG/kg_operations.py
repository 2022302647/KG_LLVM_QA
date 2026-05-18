# -*- coding: utf-8 -*-
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from utils import setup_utf8_encoding
setup_utf8_encoding()

from neo4j import GraphDatabase

class KGOperations:
    def __init__(self, uri, user, password):
        """初始化知识图谱连接"""
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
    
    def close(self):
        """关闭数据库连接"""
        self.driver.close()

# 数据库初始化功能
def initialize_database(kg):
    """初始化数据库"""
    with kg.driver.session() as session:
        # 检查数据库是否存在，创建必要的索引
        session.run("CREATE INDEX IF NOT EXISTS FOR (n:Node) ON (n.id)")
        session.run("CREATE INDEX IF NOT EXISTS FOR (n:Node) ON (n.name)")
        print("Database initialized successfully")

# 节点操作功能
def add_node(kg, label, properties):
    """添加节点"""
    with kg.driver.session() as session:
        # 构建Cypher查询
        props_str = ", ".join([f"{k}: ${k}" for k in properties.keys()])
        query = f"CREATE (n:{label} {{ {props_str} }}) RETURN n"
        
        # 执行查询
        result = session.run(query, **properties)
        nodes = [record["n"] for record in result]
        print(f"Added {len(nodes)} node(s)")
        return nodes

def find_nodes(kg, label=None, properties=None):
    """查找节点"""
    with kg.driver.session() as session:
        # 构建Cypher查询
        where_clauses = []
        params = {}
        
        if properties:
            for key, value in properties.items():
                param_name = f"p_{key}"
                where_clauses.append(f"n.{key} = ${param_name}")
                params[param_name] = value
        
        where_str = " WHERE " + " AND ".join(where_clauses) if where_clauses else ""
        label_str = f":{label}" if label else ""
        
        query = f"MATCH (n{label_str}){where_str} RETURN n"
        
        # 执行查询
        result = session.run(query, **params)
        nodes = [record["n"] for record in result]
        print(f"Found {len(nodes)} node(s)")
        return nodes

def delete_node(kg, label, property_name, property_value):
    """删除节点"""
    with kg.driver.session() as session:
        # 构建Cypher查询
        query = f"""
        MATCH (n:{label}) WHERE n.{property_name} = ${property_name}
        DETACH DELETE n
        RETURN count(n) as deleted_count
        """
        
        # 执行查询
        result = session.run(query, **{property_name: property_value})
        deleted_count = result.single()["deleted_count"]
        print(f"Deleted {deleted_count} node(s)")
        return deleted_count

def interactive_add_node(kg):
    """交互式添加节点"""
    print("\n=== 添加节点 ===")
    label = input("请输入节点标签（例如：Person）: ")
    node_id = input("请输入节点ID: ")
    name = input("请输入节点名称: ")
    
    # 构建属性字典
    properties = {"id": int(node_id), "name": name}
    
    # 可选：添加其他属性
    add_more = input("是否添加更多属性？(y/n): ")
    if add_more.lower() == "y":
        while True:
            key = input("请输入属性键名（输入'done'结束）: ")
            if key.lower() == "done":
                break
            value = input(f"请输入{key}的值: ")
            # 尝试转换为数字
            try:
                value = int(value)
            except ValueError:
                try:
                    value = float(value)
                except ValueError:
                    pass
            properties[key] = value
    
    # 添加节点
    return add_node(kg, label, properties)

def interactive_find_nodes(kg):
    """交互式查询节点"""
    print("\n=== 查询节点 ===")
    
    # 输入标签
    label = input("请输入节点标签（留空表示所有标签）: ")
    if label.strip() == "":
        label = None
    
    # 输入属性过滤条件
    properties = {}
    add_properties = input("是否添加属性过滤条件？(y/n): ")
    if add_properties.lower() == "y":
        while True:
            key = input("请输入属性键名（输入'done'结束）: ")
            if key.lower() == "done":
                break
            value = input(f"请输入{key}的值: ")
            # 尝试转换为数字
            try:
                value = int(value)
            except ValueError:
                try:
                    value = float(value)
                except ValueError:
                    pass
            properties[key] = value
    
    # 执行查询
    nodes = find_nodes(kg, label, properties)
    
    # 显示结果
    if nodes:
        print("\n找到的节点:")
        for i, node in enumerate(nodes, 1):
            print(f"\n节点 {i}:")
            print(f"  标签: {list(node.labels)}")
            print(f"  属性: {dict(node)}")
    else:
        print("未找到节点")
    
    return nodes

def interactive_add_relationship(kg):
    """交互式添加关系"""
    print("\n=== 添加关系 ===")
    
    # 输入起始节点信息
    print("\n起始节点:")
    start_label = input("请输入起始节点标签: ")
    start_property = input("请输入起始节点属性名（例如：id）: ")
    start_value = input(f"请输入起始节点的{start_property}: ")
    # 尝试转换为数字
    try:
        start_value = int(start_value)
    except ValueError:
        try:
            start_value = float(start_value)
        except ValueError:
            pass
    
    # 输入关系类型
    rel_type = input("\n请输入关系类型（例如：WORKS_FOR）: ")
    
    # 输入目标节点信息
    print("\n目标节点:")
    end_label = input("请输入目标节点标签: ")
    end_property = input("请输入目标节点属性名（例如：id）: ")
    end_value = input(f"请输入目标节点的{end_property}: ")
    # 尝试转换为数字
    try:
        end_value = int(end_value)
    except ValueError:
        try:
            end_value = float(end_value)
        except ValueError:
            pass
    
    # 输入关系属性
    properties = {}
    add_properties = input("\n是否添加关系属性？(y/n): ")
    if add_properties.lower() == "y":
        while True:
            key = input("请输入属性键名（输入'done'结束）: ")
            if key.lower() == "done":
                break
            value = input(f"请输入{key}的值: ")
            # 尝试转换为数字
            try:
                value = int(value)
            except ValueError:
                try:
                    value = float(value)
                except ValueError:
                    pass
            properties[key] = value
    
    # 添加关系
    return add_relationship(kg, start_label, start_property, start_value, 
                          rel_type, end_label, end_property, end_value, 
                          properties)

def interactive_find_relationships(kg):
    """交互式查询关系"""
    print("\n=== 查询关系 ===")
    
    # 输入起始节点标签
    start_label = input("请输入起始节点标签（留空表示任何类型）: ")
    if start_label.strip() == "":
        start_label = None
    
    # 输入关系类型
    rel_type = input("请输入关系类型（留空表示任何类型）: ")
    if rel_type.strip() == "":
        rel_type = None
    
    # 输入目标节点标签
    end_label = input("请输入目标节点标签（留空表示任何类型）: ")
    if end_label.strip() == "":
        end_label = None
    
    # 执行查询
    relationships = find_relationships(kg, start_label, end_label, rel_type)
    
    # 显示结果
    if relationships:
        print("\n找到的关系:")
        for i, (start, rel, end) in enumerate(relationships, 1):
            print(f"\n关系 {i}:")
            print(f"  起始节点: {list(start.labels)} - {dict(start)}")
            print(f"  关系: {type(rel).__name__} - {dict(rel)}")
            print(f"  目标节点: {list(end.labels)} - {dict(end)}")
    else:
        print("未找到关系")
    
    return relationships

def interactive_delete_node(kg):
    """交互式删除节点"""
    print("\n=== 删除节点 ===")
    
    # 输入节点标签
    label = input("请输入节点标签: ")
    
    # 输入属性过滤条件
    property_name = input("请输入用于标识节点的属性名（例如：id）: ")
    property_value = input(f"请输入{property_name}的值: ")
    
    # 尝试转换为数字
    try:
        property_value = int(property_value)
    except ValueError:
        try:
            property_value = float(property_value)
        except ValueError:
            pass
    
    # 先查找节点，确认存在
    print("\n验证节点是否存在...")
    nodes = find_nodes(kg, label, {property_name: property_value})
    
    if not nodes:
        print("未找到符合条件的节点")
        return 0
    
    # 显示找到的节点
    print("\n找到的节点:")
    for i, node in enumerate(nodes, 1):
        print(f"节点 {i}: {dict(node)}")
    
    # 确认删除
    confirm = input("\n确定要删除这些节点吗？(y/n): ")
    if confirm.lower() != "y":
        print("删除操作已取消")
        return 0
    
    # 执行删除
    deleted_count = delete_node(kg, label, property_name, property_value)
    
    # 显示删除结果
    if deleted_count > 0:
        print(f"\n成功删除 {deleted_count} 个节点")
    else:
        print("\n没有节点被删除")
    
    return deleted_count

def update_node_properties(kg, label, property_name, property_value, new_properties):
    """修改节点属性"""
    with kg.driver.session() as session:
        # 构建Cypher查询
        set_clauses = []
        params = {property_name: property_value}
        
        for key, value in new_properties.items():
            param_name = f"new_{key}"
            set_clauses.append(f"n.{key} = ${param_name}")
            params[param_name] = value
        
        set_str = " SET " + ", ".join(set_clauses)
        
        query = f"""
        MATCH (n:{label}) WHERE n.{property_name} = ${property_name}
        {set_str}
        RETURN n
        """
        
        # 执行查询
        result = session.run(query, **params)
        updated_nodes = [record["n"] for record in result]
        print(f"Updated {len(updated_nodes)} node(s)")
        return updated_nodes

def remove_node_property(kg, label, property_name, property_value, property_to_remove):
    """删除节点属性"""
    with kg.driver.session() as session:
        # 构建Cypher查询
        query = f"""
        MATCH (n:{label}) WHERE n.{property_name} = ${property_name}
        REMOVE n.{property_to_remove}
        RETURN n
        """
        
        # 执行查询
        result = session.run(query, **{property_name: property_value})
        updated_nodes = [record["n"] for record in result]
        print(f"Removed property from {len(updated_nodes)} node(s)")
        return updated_nodes

def interactive_update_node(kg):
    """交互式修改节点属性"""
    print("\n=== 修改节点属性 ===")
    
    # 输入节点标签
    label = input("请输入节点标签: ")
    
    # 输入标识属性
    property_name = input("请输入用于标识节点的属性名（例如：id）: ")
    property_value = input(f"请输入{property_name}的值: ")
    
    # 尝试转换为数字
    try:
        property_value = int(property_value)
    except ValueError:
        try:
            property_value = float(property_value)
        except ValueError:
            pass
    
    # 先查找节点，确认存在
    print("\n验证节点是否存在...")
    nodes = find_nodes(kg, label, {property_name: property_value})
    
    if not nodes:
        print("未找到符合条件的节点")
        return 0
    
    # 显示找到的节点
    print("\n找到的节点:")
    for i, node in enumerate(nodes, 1):
        print(f"节点 {i}: {dict(node)}")
    
    # 选择操作类型
    print("\n操作类型:")
    print("1. 修改属性值")
    print("2. 删除属性")
    operation = input("请选择操作类型 (1/2): ")
    
    if operation == "1":
        # 输入要修改的属性
        new_properties = {}
        while True:
            key = input("\n请输入要修改的属性键名（输入'done'结束）: ")
            if key.lower() == "done":
                break
            value = input(f"请输入{key}的新值: ")
            # 尝试转换为数字
            try:
                value = int(value)
            except ValueError:
                try:
                    value = float(value)
                except ValueError:
                    pass
            new_properties[key] = value
        
        if not new_properties:
            print("没有要修改的属性")
            return 0
        
        # 执行修改
        updated_nodes = update_node_properties(kg, label, property_name, property_value, new_properties)
    
    elif operation == "2":
        # 输入要删除的属性
        properties_to_remove = []
        while True:
            key = input("\n请输入要删除的属性键名（输入'done'结束）: ")
            if key.lower() == "done":
                break
            properties_to_remove.append(key)
        
        if not properties_to_remove:
            print("没有要删除的属性")
            return 0
        
        # 执行删除
        updated_nodes = nodes
        for prop in properties_to_remove:
            updated_nodes = remove_node_property(kg, label, property_name, property_value, prop)
    
    else:
        print("无效的操作类型")
        return 0
    
    # 显示修改结果
    if updated_nodes:
        print("\n修改后的节点:")
        for i, node in enumerate(updated_nodes, 1):
            print(f"节点 {i}: {dict(node)}")
    else:
        print("\n没有节点被修改")
    
    return len(updated_nodes)

# 关系操作功能
def add_relationship(kg, start_label, start_property, start_value, 
                    rel_type, end_label, end_property, end_value, 
                    properties=None):
    """添加关系"""
    with kg.driver.session() as session:
        # 构建Cypher查询，使用MERGE确保关系创建
        props_str = ", ".join([f"{k}: ${k}" for k in (properties or {}).keys()])
        if props_str:
            props_str = " { " + props_str + " }"
        
        query = f"""
        MERGE (a:{start_label} {{ {start_property}: ${start_property} }})
        MERGE (b:{end_label} {{ {end_property}: ${end_property} }})
        CREATE (a)-[r:{rel_type}{props_str}]->(b)
        RETURN r
        """
        
        # 准备参数
        params = {
            start_property: start_value,
            end_property: end_value
        }
        if properties:
            params.update(properties)
        
        # 执行查询
        result = session.run(query, **params)
        relationships = [record["r"] for record in result]
        print(f"Added {len(relationships)} relationship(s)")
        return relationships

def find_relationships(kg, start_label=None, end_label=None, rel_type=None):
    """查找关系"""
    with kg.driver.session() as session:
        # 构建Cypher查询
        start_label_str = f":{start_label}" if start_label else ""
        end_label_str = f":{end_label}" if end_label else ""
        rel_type_str = f":{rel_type}" if rel_type else ""
        
        query = f"MATCH (a{start_label_str})-[r{rel_type_str}]->(b{end_label_str}) RETURN a, r, b"
        
        # 执行查询
        result = session.run(query)
        relationships = [(record["a"], record["r"], record["b"]) for record in result]
        print(f"Found {len(relationships)} relationship(s)")
        return relationships

def delete_relationship(kg, start_label, start_property, start_value, 
                       rel_type, end_label, end_property, end_value):
    """删除关系"""
    with kg.driver.session() as session:
        # 构建Cypher查询
        query = f"""
        MATCH (a:{start_label}) WHERE a.{start_property} = ${start_property}
        MATCH (b:{end_label}) WHERE b.{end_property} = ${end_property}
        MATCH (a)-[r:{rel_type}]->(b)
        DELETE r
        RETURN count(r) as deleted_count
        """
        
        # 执行查询
        result = session.run(query, **{
            start_property: start_value,
            end_property: end_value
        })
        deleted_count = result.single()["deleted_count"]
        print(f"Deleted {deleted_count} relationship(s)")
        return deleted_count