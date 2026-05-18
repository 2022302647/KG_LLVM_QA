# 数据结构知识图谱系统

## 项目介绍

本项目是一个基于Neo4j图数据库的《数据结构——用C语言描述》知识图谱系统，包含了书籍的完整知识点结构，支持批量导入和可视化管理。

## 项目结构

```
KG_LLVM_QA/
├── utils.py             # 项目共享工具（UTF-8编码设置）
├── KG/
│   ├── app.py                # Flask后端API服务
│   ├── batch_operations.py   # 批量操作模块
│   ├── data_import_tool.py   # 知识图谱数据导入工具（支持Excel/CSV/JSON）
│   ├── data_structures_knowledge_graph.json  # 数据结构知识图谱JSON文件
│   ├── import_knowledge_graph.py  # 知识图谱导入脚本
│   ├── index.html           # 前端界面
│   ├── kg_operations.py     # 核心操作模块
│   ├── main.py              # 命令行主程序
│   ├── neo4j_connect.py     # Neo4j连接封装
│   ├── feedback/            # 用户反馈数据目录
│   └── README.md            # 项目说明文档
```

## 知识图谱JSON文件基本框架模型

### 整体结构

```json
{
  "nodes": [
    // 节点列表
  ],
  "relationships": [
    // 关系列表
  ]
}
```

### 节点结构

```json
{
  "label": "节点标签",
  "properties": {
    "id": 唯一标识,
    "name": "节点名称",
    "description": "节点描述",
    // 其他属性
  }
}
```

### 关系结构

```json
{
  "start_label": "起始节点标签",
  "start_property": "起始节点属性名",
  "start_value": "起始节点属性值",
  "rel_type": "关系类型",
  "end_label": "目标节点标签",
  "end_property": "目标节点属性名",
  "end_value": "目标节点属性值",
  "properties": {
    // 关系属性（可选）
  }
}
```

### 节点类型

- **Book**: 书籍节点
- **Chapter**: 章节节点
- **Concept**: 概念节点
- **Algorithm**: 算法节点

### 关系类型

- **CONTAINS**: 包含关系（书籍包含章节）
- **INTRODUCES**: 介绍关系（章节介绍概念）
- **PRESENTS**: 呈现关系（章节呈现算法）
- **HAS\_PART**: 包含部分关系
- **COMPOSED\_OF**: 由...组成
- **INCLUDES**: 包含关系
- **HAS**: 有
- **IMPLEMENTED\_BY**: 由...实现
- **CAN\_BE**: 可以是
- **SPECIALIZED\_BY**: 被特化为
- **PART\_OF**: 是...的一部分

## 数据结构知识图谱内容

### 书籍信息

- 书名：数据结构——用C语言描述
- 作者：严蔚敏
- 出版社：清华大学出版社

### 章节结构

1. 第一章 绪论
2. 第二章 线性表
3. 第三章 栈和队列
4. 第四章 串
5. 第五章 数组和广义表
6. 第六章 树和二叉树
7. 第七章 图
8. 第八章 动态存储管理
9. 第九章 查找
10. 第十章 内部排序
11. 第十一章 外部排序
12. 第十二章 文件

### 核心概念

- 数据结构
- 数据
- 数据元素
- 数据项
- 数据对象
- 逻辑结构
- 存储结构
- 算法
- 线性表
- 栈
- 队列
- 串
- 数组
- 广义表
- 树
- 二叉树
- 图
- 查找
- 排序
- 文件

### 核心算法

- 线性表的顺序表示和实现
- 线性表的链式表示和实现
- 栈的顺序表示和实现
- 栈的链式表示和实现
- 队列的顺序表示和实现
- 队列的链式表示和实现
- 串的模式匹配算法
- 二叉树的遍历
- 二叉树的存储结构
- 图的遍历
- 最小生成树
- 最短路径
- 拓扑排序
- 顺序查找
- 折半查找
- 二叉排序树
- 平衡二叉树
- 哈希表
- 插入排序
- 交换排序
- 选择排序
- 归并排序
- 基数排序

## 快速开始

### 1. 环境准备

- Python 3.6+
- Neo4j 4.0+
- 必要的Python库：
  - neo4j
  - flask
  - flask-cors

### 2. 安装依赖

```bash
pip install neo4j flask flask-cors
```

### 3. 配置Neo4j连接

修改以下文件中的Neo4j连接信息：

- `app.py`
- `import_knowledge_graph.py`
- `main.py`
- `batch_operations.py`

> 建议将密码等敏感信息通过环境变量管理，避免硬编码。

### 4. 导入知识图谱

```bash
python import_knowledge_graph.py
```

### 5. 启动后端服务

```bash
python app.py
```

### 6. 访问前端界面

打开浏览器访问：<http://localhost:5000>

## 功能特性

1. **节点操作**：添加、查询、修改、删除节点，删除节点属性
2. **关系操作**：添加、查询、删除关系
3. **批量操作**：批量添加节点和关系
4. **图谱可视化**：实时显示Neo4j数据库中的节点和关系
5. **交互式界面**：直观的表单输入，避免JSON格式错误
6. **API服务**：提供RESTful API支持节点/关系的完整CRUD操作
7. **反馈管理**：支持查看用户反馈数据

## 技术栈

- **后端**：Python, Flask, Neo4j
- **前端**：HTML, CSS, JavaScript, D3.js, Axios, Ant Design
- **数据库**：Neo4j
- **工具**：openpyxl, pandas（数据导入工具可选依赖）

## 注意事项

- 确保Neo4j数据库已启动
- 确保连接信息正确
- 导入知识图谱时，确保JSON文件格式正确
- 前端操作时，按照表单提示输入数据

## 扩展建议

- 添加更多书籍的知识图谱
- 实现知识图谱的自动生成功能
- 添加更丰富的可视化效果
- 实现知识图谱的搜索和推荐功能

