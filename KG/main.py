# -*- coding: utf-8 -*-
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from utils import setup_utf8_encoding
setup_utf8_encoding()

from kg_operations import KGOperations, initialize_database, add_node, find_nodes, delete_node, interactive_add_node, interactive_find_nodes, interactive_add_relationship, interactive_find_relationships, interactive_delete_node, interactive_update_node
from kg_operations import add_relationship, find_relationships, delete_relationship

class KGMain:
    def __init__(self):
        # 连接信息
        self.uri = "bolt://localhost:7687"
        self.user = "neo4j"
        self.password = "685464mjh"
        self.kg = None
    
    def connect(self):
        """连接到Neo4j数据库"""
        try:
            self.kg = KGOperations(self.uri, self.user, self.password)
            print("成功连接到Neo4j数据库")
            return True
        except Exception as e:
            print(f"连接失败: {e}")
            return False
    
    def disconnect(self):
        """关闭数据库连接"""
        if self.kg:
            self.kg.close()
            print("连接已关闭")
    
    def run_initialize_database(self):
        """运行数据库初始化功能"""
        if not self.kg:
            print("请先连接到数据库")
            return
        initialize_database(self.kg)
    
    def run_add_node(self):
        """运行添加节点功能"""
        if not self.kg:
            print("请先连接到数据库")
            return
        
        # 调用交互式添加节点功能
        interactive_add_node(self.kg)
    
    def run_find_nodes(self):
        """运行查询节点功能"""
        if not self.kg:
            print("请先连接到数据库")
            return
        
        # 调用交互式查询节点功能
        interactive_find_nodes(self.kg)
    
    def run_delete_node(self):
        """运行删除节点功能"""
        if not self.kg:
            print("请先连接到数据库")
            return
        
        # 调用交互式删除节点功能
        interactive_delete_node(self.kg)
    
    def run_add_relationship(self):
        """运行添加关系功能"""
        if not self.kg:
            print("请先连接到数据库")
            return
        
        # 调用交互式添加关系功能
        interactive_add_relationship(self.kg)
    
    def run_find_relationships(self):
        """运行查询关系功能"""
        if not self.kg:
            print("请先连接到数据库")
            return
        
        # 调用交互式查询关系功能
        interactive_find_relationships(self.kg)
    
    def run_delete_relationship(self):
        """运行删除关系功能"""
        if not self.kg:
            print("请先连接到数据库")
            return
        
        # 删除指定关系
        delete_relationship(self.kg, "Person", "id", 1, "WORKS_FOR", "Company", "id", 2)
    
    def run_update_node(self):
        """运行修改节点属性功能"""
        if not self.kg:
            print("请先连接到数据库")
            return
        
        # 调用交互式修改节点属性功能
        interactive_update_node(self.kg)
    

    
    def show_menu(self):
        """显示菜单"""
        print("\n=== 知识图谱操作 ===")
        print("1. 连接到数据库")
        print("2. 初始化数据库")
        print("3. 添加节点")
        print("4. 查询节点")
        print("5. 修改节点属性")
        print("6. 删除节点")
        print("7. 添加关系")
        print("8. 查询关系")
        print("9. 删除关系")
        print("10. 断开连接")
        print("0. 退出")
    
    def run(self):
        """运行主程序"""
        while True:
            self.show_menu()
            choice = input("请输入您的选择: ")
            
            if choice == "1":
                self.connect()
            elif choice == "2":
                self.run_initialize_database()
            elif choice == "3":
                self.run_add_node()
            elif choice == "4":
                self.run_find_nodes()
            elif choice == "5":
                self.run_update_node()
            elif choice == "6":
                self.run_delete_node()
            elif choice == "7":
                self.run_add_relationship()
            elif choice == "8":
                self.run_find_relationships()
            elif choice == "9":
                self.run_delete_relationship()
            elif choice == "10":
                self.disconnect()
            elif choice == "0":
                self.disconnect()
                print("退出中...")
                break
            else:
                print("无效的选择，请重试")

if __name__ == "__main__":
    main = KGMain()
    main.run()