# -*- coding: utf-8 -*-
"""
大学数据结构课程知识点问答系统
结合知识图谱和LLVM语言模型的混合问答系统
"""
from flask import Flask, render_template, request, jsonify
import json
import os
import sys

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(__file__))

# 导入混合问答系统
from hybrid_qa_system import get_qa_system, HybridQASystem

app = Flask(__name__)

# 初始化问答系统
qa_system = get_qa_system()


@app.route('/')
def index():
    """首页"""
    return render_template('index.html')


@app.route('/api/ask', methods=['POST'])
def ask():
    """处理提问请求"""
    data = request.get_json()
    question = data.get('question', '')
    
    if not question:
        return jsonify({"error": "问题不能为空"})
    
    try:
        # 使用混合问答系统获取答案
        result = qa_system.answer(question)
        
        return jsonify({
            "question": result["question"],
            "answer": result["answer"],
            "source": result["source"],
            "keywords": result["context"]["keywords"],
            "matched_concepts": [c["name"] for c in result["context"]["matched_concepts"]]
        })
    except Exception as e:
        print(f"处理问题时出错: {str(e)}")
        return jsonify({
            "question": question,
            "answer": "抱歉，系统处理问题时出现了错误，请稍后再试。",
            "source": "error"
        })


@app.route('/api/suggestions', methods=['POST'])
def get_suggestions():
    """获取问题建议"""
    data = request.get_json()
    question = data.get('question', '')
    
    try:
        suggestions = qa_system.get_suggestions(question)
        return jsonify({"suggestions": suggestions})
    except Exception as e:
        print(f"获取建议时出错: {str(e)}")
        return jsonify({"suggestions": []})


@app.route('/api/concepts', methods=['GET'])
def get_concepts():
    """获取所有概念列表"""
    try:
        concepts = []
        for name, nodes in qa_system.retriever.concept_index.items():
            for node in nodes:
                concept = {
                    "name": node.get("properties", {}).get("name"),
                    "description": node.get("properties", {}).get("description"),
                    "label": node.get("label")
                }
                if concept not in concepts:
                    concepts.append(concept)
        
        return jsonify({"concepts": concepts})
    except Exception as e:
        print(f"获取概念列表时出错: {str(e)}")
        return jsonify({"concepts": []})


@app.route('/api/feedback', methods=['POST'])
def submit_feedback():
    """处理反馈提交"""
    try:
        # 获取表单数据
        feedback_type = request.form.get('type')
        content = request.form.get('content')
        contact = request.form.get('contact')
        image = request.files.get('image')
        
        if not feedback_type or not content:
            return jsonify({"success": False, "error": "反馈类型和内容不能为空"})
        
        # 确保反馈目录存在
        feedback_dir = os.path.join(os.path.dirname(__file__), 'feedback')
        os.makedirs(feedback_dir, exist_ok=True)
        
        # 保存反馈数据
        import datetime
        import json
        import base64
        
        # 生成唯一ID
        feedback_id = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
        
        # 构建反馈数据
        feedback_data = {
            "id": feedback_id,
            "type": feedback_type,
            "content": content,
            "contact": contact,
            "timestamp": datetime.datetime.now().isoformat()
        }
        
        # 处理图片
        if image:
            # 保存图片
            image_filename = f"{feedback_id}_{image.filename}"
            image_path = os.path.join(feedback_dir, image_filename)
            image.save(image_path)
            feedback_data["image"] = image_filename
        
        # 保存反馈数据到JSON文件
        feedback_file = os.path.join(feedback_dir, f"{feedback_id}.json")
        with open(feedback_file, 'w', encoding='utf-8') as f:
            json.dump(feedback_data, f, ensure_ascii=False, indent=2)
        
        # 同时保存到一个汇总文件，方便KG模块查看
        summary_file = os.path.join(feedback_dir, "feedback_summary.json")
        if os.path.exists(summary_file):
            with open(summary_file, 'r', encoding='utf-8') as f:
                try:
                    summaries = json.load(f)
                except:
                    summaries = []
        else:
            summaries = []
        
        summaries.append(feedback_data)
        
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summaries, f, ensure_ascii=False, indent=2)
        
        # 复制到KG模块的反馈目录，方便查看
        kg_feedback_dir = os.path.join(os.path.dirname(__file__), '../KG/feedback')
        os.makedirs(kg_feedback_dir, exist_ok=True)
        
        # 复制JSON文件
        import shutil
        kg_feedback_file = os.path.join(kg_feedback_dir, f"{feedback_id}.json")
        shutil.copy(feedback_file, kg_feedback_file)
        
        # 复制图片（如果有）
        if image:
            kg_image_path = os.path.join(kg_feedback_dir, image_filename)
            shutil.copy(image_path, kg_image_path)
        
        # 复制汇总文件
        kg_summary_file = os.path.join(kg_feedback_dir, "feedback_summary.json")
        shutil.copy(summary_file, kg_summary_file)
        
        return jsonify({"success": True, "message": "反馈提交成功"})
    except Exception as e:
        print(f"处理反馈时出错: {str(e)}")
        return jsonify({"success": False, "error": "处理反馈时发生错误"})


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
