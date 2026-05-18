# -*- coding: utf-8 -*-
"""
知识图谱数据导入工具
支持从Excel/CSV文件批量导入数据到Neo4j
"""
import json
import os
import sys
from typing import Dict, List, Any

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from utils import setup_utf8_encoding
setup_utf8_encoding()

try:
    import openpyxl
    EXCEL_SUPPORT = True
except ImportError:
    EXCEL_SUPPORT = False
    print("警告: 未安装openpyxl，将无法处理Excel文件")

try:
    import pandas as pd
    PANDAS_SUPPORT = True
except ImportError:
    PANDAS_SUPPORT = False
    print("警告: 未安装pandas，将无法处理CSV文件")


class DataImportTool:
    """知识图谱数据导入工具"""
    
    def __init__(self):
        self.nodes = []
        self.relationships = []
        self.node_id_counter = 1
    
    def generate_node_id(self) -> int:
        """生成唯一节点ID"""
        current_id = self.node_id_counter
        self.node_id_counter += 1
        return current_id
    
    def add_node(self, label: str, name: str, **properties):
        """添加节点"""
        node = {
            "label": label,
            "properties": {
                "id": self.generate_node_id(),
                "name": name,
                **properties
            }
        }
        self.nodes.append(node)
        return node
    
    def add_relationship(self, start_name: str, end_name: str, rel_type: str):
        """添加关系（通过名称匹配）"""
        relationship = {
            "start_label": "Concept",
            "start_value": start_name,
            "end_label": "Concept",
            "end_value": end_name,
            "rel_type": rel_type
        }
        self.relationships.append(relationship)
        return relationship
    
    def load_from_excel(self, file_path: str):
        """从Excel文件加载数据"""
        if not EXCEL_SUPPORT:
            raise ImportError("请安装openpyxl: pip install openpyxl")
        
        wb = openpyxl.load_workbook(file_path)
        
        # 加载节点数据
        if "nodes" in wb.sheetnames:
            ws = wb["nodes"]
            for row in ws.iter_rows(min_row=2, values_only=True):
                if row[0] and row[1]:  # label和name不为空
                    label = row[0]
                    name = row[1]
                    properties = {}
                    # 处理额外属性
                    if row[2]:  # description
                        properties["description"] = row[2]
                    if row[3]:  # difficulty
                        properties["difficulty"] = row[3]
                    if row[4]:  # time_complexity
                        properties["time_complexity"] = row[4]
                    if row[5]:  # space_complexity
                        properties["space_complexity"] = row[5]
                    self.add_node(label, name, **properties)
        
        # 加载关系数据
        if "relationships" in wb.sheetnames:
            ws = wb["relationships"]
            for row in ws.iter_rows(min_row=2, values_only=True):
                if row[0] and row[1] and row[2]:
                    self.add_relationship(row[0], row[1], row[2])
    
    def load_from_csv(self, nodes_file: str, relationships_file: str = None):
        """从CSV文件加载数据"""
        if not PANDAS_SUPPORT:
            raise ImportError("请安装pandas: pip install pandas")
        
        # 加载节点数据
        nodes_df = pd.read_csv(nodes_file, encoding='utf-8')
        for _, row in nodes_df.iterrows():
            if pd.notna(row.get('label')) and pd.notna(row.get('name')):
                label = row['label']
                name = row['name']
                properties = {}
                if pd.notna(row.get('description')):
                    properties["description"] = row['description']
                if pd.notna(row.get('difficulty')):
                    properties["difficulty"] = row['difficulty']
                if pd.notna(row.get('time_complexity')):
                    properties["time_complexity"] = row['time_complexity']
                if pd.notna(row.get('space_complexity')):
                    properties["space_complexity"] = row['space_complexity']
                self.add_node(label, name, **properties)
        
        # 加载关系数据
        if relationships_file and os.path.exists(relationships_file):
            rels_df = pd.read_csv(relationships_file, encoding='utf-8')
            for _, row in rels_df.iterrows():
                if pd.notna(row.get('start')) and pd.notna(row.get('end')) and pd.notna(row.get('type')):
                    self.add_relationship(row['start'], row['end'], row['type'])
    
    def load_from_json(self, file_path: str):
        """从JSON文件加载数据"""
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            self.nodes.extend(data.get("nodes", []))
            self.relationships.extend(data.get("relationships", []))
            # 更新ID计数器
            max_id = 1
            for node in self.nodes:
                node_id = node.get("properties", {}).get("id", 0)
                if node_id > max_id:
                    max_id = node_id
            self.node_id_counter = max_id + 1
    
    def save_to_json(self, file_path: str):
        """保存为JSON格式"""
        output = {
            "nodes": self.nodes,
            "relationships": self.relationships
        }
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(output, f, ensure_ascii=False, indent=2)
        print(f"数据已保存到: {file_path}")
    
    def generate_excel_template(self, file_path: str):
        """生成Excel模板文件"""
        if not EXCEL_SUPPORT:
            raise ImportError("请安装openpyxl: pip install openpyxl")
        
        wb = openpyxl.Workbook()
        
        # 创建节点表
        nodes_ws = wb.active
        nodes_ws.title = "nodes"
        nodes_ws.append(["label", "name", "description", "difficulty", "time_complexity", "space_complexity"])
        # 添加示例数据
        nodes_ws.append(["Concept", "线性表", "由n个数据元素组成的有限序列", "基础", "", ""])
        nodes_ws.append(["Concept", "栈", "特殊的线性表，只能在一端进行插入和删除", "基础", "", ""])
        nodes_ws.append(["Algorithm", "快速排序", "基于分治思想的排序算法", "中等", "O(n log n)", "O(log n)"])
        
        # 创建关系表
        rels_ws = wb.create_sheet("relationships")
        rels_ws.append(["start", "end", "type"])
        # 添加示例数据
        rels_ws.append(["线性表", "栈", "RELATED_TO"])
        rels_ws.append(["线性表", "队列", "RELATED_TO"])
        rels_ws.append(["快速排序", "排序", "HAS_ALGORITHM"])
        
        wb.save(file_path)
        print(f"Excel模板已生成: {file_path}")
    
    def generate_csv_template(self, nodes_file: str, relationships_file: str):
        """生成CSV模板文件"""
        if not PANDAS_SUPPORT:
            raise ImportError("请安装pandas: pip install pandas")
        
        # 节点模板
        nodes_data = [
            {"label": "Concept", "name": "线性表", "description": "由n个数据元素组成的有限序列", "difficulty": "基础", "time_complexity": "", "space_complexity": ""},
            {"label": "Concept", "name": "栈", "description": "特殊的线性表", "difficulty": "基础", "time_complexity": "", "space_complexity": ""},
            {"label": "Algorithm", "name": "快速排序", "description": "基于分治思想的排序算法", "difficulty": "中等", "time_complexity": "O(n log n)", "space_complexity": "O(log n)"}
        ]
        nodes_df = pd.DataFrame(nodes_data)
        nodes_df.to_csv(nodes_file, index=False, encoding='utf-8')
        
        # 关系模板
        rels_data = [
            {"start": "线性表", "end": "栈", "type": "RELATED_TO"},
            {"start": "线性表", "end": "队列", "type": "RELATED_TO"},
            {"start": "快速排序", "end": "排序", "type": "HAS_ALGORITHM"}
        ]
        rels_df = pd.DataFrame(rels_data)
        rels_df.to_csv(relationships_file, index=False, encoding='utf-8')
        
        print(f"CSV模板已生成: {nodes_file} 和 {relationships_file}")
    
    def preview(self, node_count: int = 5, rel_count: int = 5):
        """预览数据"""
        print(f"\n=== 数据预览 ===")
        print(f"节点总数: {len(self.nodes)}")
        print(f"关系总数: {len(self.relationships)}")
        
        print("\n--- 节点示例 ---")
        for i, node in enumerate(self.nodes[:node_count]):
            props = node.get("properties", {})
            print(f"{i+1}. [{node['label']}] {props.get('name')}")
        
        print("\n--- 关系示例 ---")
        for i, rel in enumerate(self.relationships[:rel_count]):
            print(f"{i+1}. {rel['start_value']} -{rel['rel_type']}-> {rel['end_value']}")
    
    def validate(self) -> List[str]:
        """验证数据完整性"""
        errors = []
        
        # 检查节点
        node_names = set()
        for node in self.nodes:
            props = node.get("properties", {})
            name = props.get("name")
            if not name:
                errors.append(f"节点缺少名称: {node}")
            else:
                node_names.add(name)
        
        # 检查关系（确保起止节点存在）
        for rel in self.relationships:
            if rel['start_value'] not in node_names:
                errors.append(f"关系起始节点不存在: {rel['start_value']}")
            if rel['end_value'] not in node_names:
                errors.append(f"关系终止节点不存在: {rel['end_value']}")
        
        return errors


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="知识图谱数据导入工具")
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # 生成模板命令
    template_parser = subparsers.add_parser('template', help='生成数据模板')
    template_parser.add_argument('-t', '--type', choices=['excel', 'csv'], default='excel', help='模板类型')
    template_parser.add_argument('-o', '--output', help='输出文件路径')
    
    # 转换命令
    convert_parser = subparsers.add_parser('convert', help='转换数据格式')
    convert_parser.add_argument('-i', '--input', required=True, help='输入文件路径')
    convert_parser.add_argument('-o', '--output', required=True, help='输出JSON文件路径')
    convert_parser.add_argument('-t', '--type', choices=['excel', 'csv', 'json'], help='输入类型（自动检测）')
    
    # 验证命令
    validate_parser = subparsers.add_parser('validate', help='验证JSON数据')
    validate_parser.add_argument('-i', '--input', required=True, help='输入JSON文件路径')
    
    args = parser.parse_args()
    
    if args.command == 'template':
        tool = DataImportTool()
        if args.type == 'excel':
            output = args.output or 'kg_template.xlsx'
            tool.generate_excel_template(output)
        else:
            nodes_file = args.output or 'nodes_template.csv'
            rels_file = 'relationships_template.csv'
            tool.generate_csv_template(nodes_file, rels_file)
    
    elif args.command == 'convert':
        tool = DataImportTool()
        
        # 自动检测文件类型
        input_type = args.type
        if not input_type:
            if args.input.endswith('.xlsx'):
                input_type = 'excel'
            elif args.input.endswith('.csv'):
                input_type = 'csv'
            elif args.input.endswith('.json'):
                input_type = 'json'
        
        if input_type == 'excel':
            tool.load_from_excel(args.input)
        elif input_type == 'csv':
            tool.load_from_csv(args.input, args.input.replace('nodes', 'relationships'))
        elif input_type == 'json':
            tool.load_from_json(args.input)
        
        tool.preview()
        tool.save_to_json(args.output)
        
        # 验证数据
        errors = tool.validate()
        if errors:
            print("\n=== 数据验证错误 ===")
            for error in errors:
                print(f"❌ {error}")
        else:
            print("\n✅ 数据验证通过")
    
    elif args.command == 'validate':
        tool = DataImportTool()
        tool.load_from_json(args.input)
        
        errors = tool.validate()
        if errors:
            print("=== 数据验证错误 ===")
            for error in errors:
                print(f"❌ {error}")
        else:
            print("✅ 数据验证通过")
            tool.preview()
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()