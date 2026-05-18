# -*- coding: utf-8 -*-
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from kg_operations import KGOperations, add_node, find_nodes, delete_node, add_relationship, find_relationships, delete_relationship, update_node_properties, remove_node_property
from batch_operations import batch_add_nodes, batch_add_relationships, batch_update_nodes, batch_delete_nodes

app = Flask(__name__)
CORS(app)  # 允许跨域请求

# Neo4j连接信息
URI = "bolt://localhost:7687"
USER = "neo4j"
PASSWORD = "685464mjh"

# 节点操作API
@app.route('/api/nodes', methods=['POST'])
def api_add_node():
    """添加节点"""
    data = request.json
    label = data.get('label')
    properties = data.get('properties')
    
    if not label or not properties:
        return jsonify({"error": "缺少必要参数"}), 400
    
    kg = KGOperations(URI, USER, PASSWORD)
    try:
        nodes = add_node(kg, label, properties)
        return jsonify({"success": True, "nodes": [dict(node) for node in nodes]})
    finally:
        kg.close()

@app.route('/api/nodes', methods=['GET'])
def api_find_nodes():
    """查询节点"""
    label = request.args.get('label')
    properties = request.args.to_dict()
    if 'label' in properties:
        del properties['label']
    
    kg = KGOperations(URI, USER, PASSWORD)
    try:
        nodes = find_nodes(kg, label, properties)
        return jsonify({"success": True, "nodes": [dict(node) for node in nodes]})
    finally:
        kg.close()

@app.route('/api/nodes', methods=['DELETE'])
def api_delete_node():
    """删除节点"""
    data = request.json
    label = data.get('label')
    property_name = data.get('property_name')
    property_value = data.get('property_value')
    
    if not label or not property_name or property_value is None:
        return jsonify({"error": "缺少必要参数"}), 400
    
    kg = KGOperations(URI, USER, PASSWORD)
    try:
        deleted_count = delete_node(kg, label, property_name, property_value)
        return jsonify({"success": True, "deleted_count": deleted_count})
    finally:
        kg.close()

@app.route('/api/nodes/update', methods=['PUT'])
def api_update_node():
    """更新节点属性"""
    data = request.json
    label = data.get('label')
    property_name = data.get('property_name')
    property_value = data.get('property_value')
    new_properties = data.get('new_properties')
    
    if not label or not property_name or property_value is None or not new_properties:
        return jsonify({"error": "缺少必要参数"}), 400
    
    kg = KGOperations(URI, USER, PASSWORD)
    try:
        updated_nodes = update_node_properties(kg, label, property_name, property_value, new_properties)
        return jsonify({"success": True, "nodes": [dict(node) for node in updated_nodes]})
    finally:
        kg.close()

@app.route('/api/nodes/property', methods=['DELETE'])
def api_remove_node_property():
    """删除节点属性"""
    data = request.json
    label = data.get('label')
    property_name = data.get('property_name')
    property_value = data.get('property_value')
    property_to_remove = data.get('property_to_remove')

    if not all([label, property_name, property_value is not None, property_to_remove]):
        return jsonify({"error": "缺少必要参数"}), 400

    kg = KGOperations(URI, USER, PASSWORD)
    try:
        updated_nodes = remove_node_property(kg, label, property_name, property_value, property_to_remove)
        return jsonify({"success": True, "nodes": [dict(node) for node in updated_nodes]})
    finally:
        kg.close()

# 关系操作API
@app.route('/api/relationships', methods=['POST'])
def api_add_relationship():
    """添加关系"""
    data = request.json
    start_label = data.get('start_label')
    start_property = data.get('start_property')
    start_value = data.get('start_value')
    rel_type = data.get('rel_type')
    end_label = data.get('end_label')
    end_property = data.get('end_property')
    end_value = data.get('end_value')
    properties = data.get('properties', {})
    
    if not all([start_label, start_property, start_value, rel_type, end_label, end_property, end_value]):
        return jsonify({"error": "缺少必要参数"}), 400
    
    kg = KGOperations(URI, USER, PASSWORD)
    try:
        relationships = add_relationship(kg, start_label, start_property, start_value, rel_type, end_label, end_property, end_value, properties)
        return jsonify({"success": True, "relationships": [dict(rel) for rel in relationships]})
    finally:
        kg.close()

@app.route('/api/relationships', methods=['GET'])
def api_find_relationships():
    """查询关系"""
    start_label = request.args.get('start_label')
    end_label = request.args.get('end_label')
    rel_type = request.args.get('rel_type')
    
    kg = KGOperations(URI, USER, PASSWORD)
    try:
        relationships = find_relationships(kg, start_label, end_label, rel_type)
        result = []
        for start, rel, end in relationships:
            result.append({
                "start": dict(start),
                "relationship": dict(rel),
                "end": dict(end)
            })
        return jsonify({"success": True, "relationships": result})
    finally:
        kg.close()

@app.route('/api/relationships', methods=['DELETE'])
def api_delete_relationship():
    """删除关系"""
    data = request.json
    start_label = data.get('start_label')
    start_property = data.get('start_property')
    start_value = data.get('start_value')
    rel_type = data.get('rel_type')
    end_label = data.get('end_label')
    end_property = data.get('end_property')
    end_value = data.get('end_value')
    
    if not all([start_label, start_property, start_value, rel_type, end_label, end_property, end_value]):
        return jsonify({"error": "缺少必要参数"}), 400
    
    kg = KGOperations(URI, USER, PASSWORD)
    try:
        deleted_count = delete_relationship(kg, start_label, start_property, start_value, rel_type, end_label, end_property, end_value)
        return jsonify({"success": True, "deleted_count": deleted_count})
    finally:
        kg.close()

# 批量操作API
@app.route('/api/batch/nodes', methods=['POST'])
def api_batch_add_nodes():
    """批量添加节点"""
    data = request.json
    label = data.get('label')
    nodes_data = data.get('nodes_data')
    
    if not label or not nodes_data:
        return jsonify({"error": "缺少必要参数"}), 400
    
    kg = KGOperations(URI, USER, PASSWORD)
    try:
        nodes = batch_add_nodes(kg, label, nodes_data)
        return jsonify({"success": True, "nodes": [dict(node) for node in nodes]})
    finally:
        kg.close()

@app.route('/api/batch/relationships', methods=['POST'])
def api_batch_add_relationships():
    """批量添加关系"""
    data = request.json
    relationships_data = data.get('relationships_data')
    
    if not relationships_data:
        return jsonify({"error": "缺少必要参数"}), 400
    
    kg = KGOperations(URI, USER, PASSWORD)
    try:
        added_count = batch_add_relationships(kg, relationships_data)
        return jsonify({"success": True, "added_count": added_count})
    finally:
        kg.close()

@app.route('/api/batch/nodes/update', methods=['PUT'])
def api_batch_update_nodes():
    """批量更新节点"""
    data = request.json
    label = data.get('label')
    property_name = data.get('property_name')
    nodes_updates = data.get('nodes_updates')
    
    if not label or not property_name or not nodes_updates:
        return jsonify({"error": "缺少必要参数"}), 400
    
    kg = KGOperations(URI, USER, PASSWORD)
    try:
        updated_nodes = batch_update_nodes(kg, label, property_name, nodes_updates)
        return jsonify({"success": True, "nodes": [dict(node) for node in updated_nodes]})
    finally:
        kg.close()

@app.route('/api/batch/nodes', methods=['DELETE'])
def api_batch_delete_nodes():
    """批量删除节点"""
    data = request.json
    label = data.get('label')
    property_name = data.get('property_name')
    property_values = data.get('property_values')
    
    if not label or not property_name or not property_values:
        return jsonify({"error": "缺少必要参数"}), 400
    
    kg = KGOperations(URI, USER, PASSWORD)
    try:
        deleted_count = batch_delete_nodes(kg, label, property_name, property_values)
        return jsonify({"success": True, "deleted_count": deleted_count})
    finally:
        kg.close()

@app.route('/')
def index():
    """ serve 前端页面 """
    return send_from_directory('.', 'index.html')


@app.route('/feedback/<path:filename>')
def serve_feedback_files(filename):
    """ 提供反馈文件的静态访问 """
    import os
    feedback_dir = os.path.join(os.path.dirname(__file__), 'feedback')
    return send_from_directory(feedback_dir, filename)


@app.route('/api/feedback', methods=['GET'])
def get_feedback():
    """ 获取反馈数据 """
    import os
    import json
    
    feedback_dir = os.path.join(os.path.dirname(__file__), 'feedback')
    summary_file = os.path.join(feedback_dir, 'feedback_summary.json')
    
    if not os.path.exists(summary_file):
        return jsonify({"success": True, "feedback": []})
    
    try:
        with open(summary_file, 'r', encoding='utf-8') as f:
            feedback_data = json.load(f)
        return jsonify({"success": True, "feedback": feedback_data})
    except Exception as e:
        print(f"读取反馈数据时出错: {str(e)}")
        return jsonify({"success": False, "error": "读取反馈数据失败"})


if __name__ == '__main__':
    app.run(debug=True, port=5000)
