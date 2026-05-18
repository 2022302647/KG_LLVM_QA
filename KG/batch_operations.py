# -*- coding: utf-8 -*-
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from utils import setup_utf8_encoding
setup_utf8_encoding()

from neo4j import GraphDatabase

class KGBatchOperations:
    def __init__(self, uri, user, password):
        """初始化知识图谱连接"""
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
    
    def close(self):
        """关闭数据库连接"""
        self.driver.close()

def batch_add_nodes(kg, label, nodes_data):
    """批量添加节点
    
    Args:
        kg: KGBatchOperations实例
        label: 节点标签
        nodes_data: 节点数据列表，每个元素是属性字典
    """
    with kg.driver.session() as session:
        # 构建Cypher查询
        query = f"""
        UNWIND $nodes as node
        CREATE (n:{label} )
        SET n = node
        RETURN n
        """
        
        # 执行查询
        result = session.run(query, nodes=nodes_data)
        nodes = [record["n"] for record in result]
        print(f"Batch added {len(nodes)} node(s)")
        return nodes

def batch_add_relationships(kg, relationships_data):
    """批量添加关系
    
    Args:
        kg: KGBatchOperations实例
        relationships_data: 关系数据列表，每个元素包含：
            start_label, start_property, start_value,
            rel_type,
            end_label, end_property, end_value,
            properties (可选)
    """
    with kg.driver.session() as session:
        # 逐个添加关系
        added_count = 0
        for rel_data in relationships_data:
            # 构建Cypher查询
            start_label = rel_data['start_label']
            start_property = rel_data['start_property']
            start_value = rel_data['start_value']
            rel_type = rel_data['rel_type']
            end_label = rel_data['end_label']
            end_property = rel_data['end_property']
            end_value = rel_data['end_value']
            
            # 构建查询
            query = "MERGE (a:" + start_label + " { " + start_property + ": $start_value }) "
            query += "MERGE (b:" + end_label + " { " + end_property + ": $end_value }) "
            query += "CREATE (a)-[r:" + rel_type + "]->(b) "
            
            # 准备参数
            params = {
                "start_value": start_value,
                "end_value": end_value
            }
            
            # 添加关系属性
            if rel_data.get('properties'):
                set_clauses = []
                for key, value in rel_data['properties'].items():
                    param_name = "rel_" + key
                    set_clauses.append("r." + key + " = $" + param_name)
                    params[param_name] = value
                
                if set_clauses:
                    query += "SET " + ", ".join(set_clauses) + " "
            
            query += "RETURN r"
            
            # 执行查询
            result = session.run(query, **params)
            relationships = [record["r"] for record in result]
            added_count += len(relationships)
        
        print(f"Batch added {added_count} relationship(s)")
        return added_count

def batch_update_nodes(kg, label, property_name, nodes_updates):
    """批量更新节点属性
    
    Args:
        kg: KGBatchOperations实例
        label: 节点标签
        property_name: 标识属性名
        nodes_updates: 更新数据列表，每个元素包含：
            property_value: 标识属性值
            new_properties: 新属性字典
    """
    with kg.driver.session() as session:
        # 构建Cypher查询
        query = f"""
        UNWIND $updates as update
        MATCH (n:{label} ) WHERE n.{property_name} = update.property_value
        SET n += update.new_properties
        RETURN n
        """
        
        # 执行查询
        result = session.run(query, updates=nodes_updates)
        updated_nodes = [record["n"] for record in result]
        print(f"Batch updated {len(updated_nodes)} node(s)")
        return updated_nodes

def batch_delete_nodes(kg, label, property_name, property_values):
    """批量删除节点
    
    Args:
        kg: KGBatchOperations实例
        label: 节点标签
        property_name: 标识属性名
        property_values: 标识属性值列表
    """
    with kg.driver.session() as session:
        # 构建Cypher查询
        query = f"""
        UNWIND $values as value
        MATCH (n:{label} ) WHERE n.{property_name} = value
        DETACH DELETE n
        RETURN count(n) as deleted_count
        """
        
        # 执行查询
        result = session.run(query, values=property_values)
        deleted_count = result.single()["deleted_count"]
        print(f"Batch deleted {deleted_count} node(s)")
        return deleted_count

def interactive_batch_add_nodes(kg):
    """交互式批量添加节点"""
    print("\n=== 批量添加节点 ===")
    
    # 输入节点标签
    label = input("请输入节点标签: ")
    
    # 输入节点数据
    nodes_data = []
    print("\n请输入节点数据（输入'done'结束）:")
    while True:
        node_id = input("请输入节点ID: ").strip()
        if node_id.lower() == "done":
            break
        
        # 验证节点ID是否为数字
        if not node_id.isdigit():
            print("节点ID必须是数字，请重新输入")
            continue
        
        name = input("请输入节点名称: ").strip()
        
        # 构建节点属性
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
        
        nodes_data.append(properties)
    
    if not nodes_data:
        print("没有节点数据")
        return 0
    
    # 执行批量添加
    nodes = batch_add_nodes(kg, label, nodes_data)
    
    # 显示结果
    if nodes:
        print("\n成功添加的节点:")
        for i, node in enumerate(nodes, 1):
            print(f"节点 {i}: {dict(node)}")
    
    return len(nodes)

def interactive_batch_add_relationships(kg):
    """交互式批量添加关系"""
    print("\n=== 批量添加关系 ===")
    
    # 输入关系数据
    relationships_data = []
    print("\n请输入关系数据（输入'done'结束）:")
    while True:
        # 输入起始节点信息
        print("\n起始节点:")
        start_label = input("请输入起始节点标签: ")
        if start_label.lower() == "done":
            break
        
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
        
        # 构建关系数据
        rel_data = {
            "start_label": start_label,
            "start_property": start_property,
            "start_value": start_value,
            "rel_type": rel_type,
            "end_label": end_label,
            "end_property": end_property,
            "end_value": end_value,
            "properties": properties
        }
        relationships_data.append(rel_data)
    
    if not relationships_data:
        print("没有关系数据")
        return 0
    
    # 执行批量添加
    added_count = batch_add_relationships(kg, relationships_data)
    
    # 显示结果
    if added_count > 0:
        print(f"\n成功添加 {added_count} 个关系")
    
    return added_count

def interactive_batch_update_nodes(kg):
    """交互式批量更新节点属性"""
    print("\n=== 批量更新节点属性 ===")
    
    # 输入节点标签
    label = input("请输入节点标签: ")
    
    # 输入标识属性
    property_name = input("请输入用于标识节点的属性名（例如：id）: ")
    
    # 输入更新数据
    nodes_updates = []
    print("\n请输入更新数据（输入'done'结束）:")
    while True:
        property_value = input(f"请输入{property_name}的值: ")
        if property_value.lower() == "done":
            break
        
        # 尝试转换为数字
        try:
            property_value = int(property_value)
        except ValueError:
            try:
                property_value = float(property_value)
            except ValueError:
                pass
        
        # 输入要修改的属性
        new_properties = {}
        while True:
            key = input("请输入要修改的属性键名（输入'done'结束）: ")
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
            continue
        
        # 构建更新数据
        update_data = {
            "property_value": property_value,
            "new_properties": new_properties
        }
        nodes_updates.append(update_data)
    
    if not nodes_updates:
        print("没有更新数据")
        return 0
    
    # 执行批量更新
    updated_nodes = batch_update_nodes(kg, label, property_name, nodes_updates)
    
    # 显示结果
    if updated_nodes:
        print("\n成功更新的节点:")
        for i, node in enumerate(updated_nodes, 1):
            print(f"节点 {i}: {dict(node)}")
    
    return len(updated_nodes)

def interactive_batch_delete_nodes(kg):
    """交互式批量删除节点"""
    print("\n=== 批量删除节点 ===")
    
    # 输入节点标签
    label = input("请输入节点标签: ")
    
    # 输入标识属性
    property_name = input("请输入用于标识节点的属性名（例如：id）: ")
    
    # 输入要删除的节点标识值
    property_values = []
    print("\n请输入要删除的节点标识值（输入'done'结束）:")
    while True:
        property_value = input(f"请输入{property_name}的值: ")
        if property_value.lower() == "done":
            break
        
        # 尝试转换为数字
        try:
            property_value = int(property_value)
        except ValueError:
            try:
                property_value = float(property_value)
            except ValueError:
                pass
        
        property_values.append(property_value)
    
    if not property_values:
        print("没有要删除的节点")
        return 0
    
    # 执行批量删除
    deleted_count = batch_delete_nodes(kg, label, property_name, property_values)
    
    # 显示结果
    if deleted_count > 0:
        print(f"\n成功删除 {deleted_count} 个节点")
    else:
        print("\n没有节点被删除")
    
    return deleted_count

class KGBatchMain:
    def __init__(self):
        # 连接信息
        self.uri = "bolt://localhost:7687"
        self.user = "neo4j"
        self.password = "685464mjh"
    
    def show_menu(self):
        """显示批量操作菜单"""
        print("\n=== 批量操作 ===")
        print("1. 批量添加节点")
        print("2. 批量添加关系")
        print("3. 批量更新节点属性")
        print("4. 批量删除节点")
        print("0. 退出")
    
    def run_batch_add_nodes(self):
        """运行批量添加节点功能"""
        # 创建批量操作实例
        batch_kg = KGBatchOperations(self.uri, self.user, self.password)
        try:
            # 调用交互式批量添加节点功能
            interactive_batch_add_nodes(batch_kg)
        finally:
            batch_kg.close()
    
    def run_batch_add_relationships(self):
        """运行批量添加关系功能"""
        # 创建批量操作实例
        batch_kg = KGBatchOperations(self.uri, self.user, self.password)
        try:
            # 调用交互式批量添加关系功能
            interactive_batch_add_relationships(batch_kg)
        finally:
            batch_kg.close()
    
    def run_batch_update_nodes(self):
        """运行批量更新节点属性功能"""
        # 创建批量操作实例
        batch_kg = KGBatchOperations(self.uri, self.user, self.password)
        try:
            # 调用交互式批量更新节点属性功能
            interactive_batch_update_nodes(batch_kg)
        finally:
            batch_kg.close()
    
    def run_batch_delete_nodes(self):
        """运行批量删除节点功能"""
        # 创建批量操作实例
        batch_kg = KGBatchOperations(self.uri, self.user, self.password)
        try:
            # 调用交互式批量删除节点功能
            interactive_batch_delete_nodes(batch_kg)
        finally:
            batch_kg.close()
    
    def run(self):
        """运行批量操作主程序"""
        while True:
            self.show_menu()
            choice = input("请输入您的选择: ")
            
            if choice == "1":
                self.run_batch_add_nodes()
            elif choice == "2":
                self.run_batch_add_relationships()
            elif choice == "3":
                self.run_batch_update_nodes()
            elif choice == "4":
                self.run_batch_delete_nodes()
            elif choice == "0":
                print("退出中...")
                break
            else:
                print("无效的选择，请重试")

if __name__ == "__main__":
    main = KGBatchMain()
    main.run()
