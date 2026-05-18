# 大学数据结构课程知识点问答系统

## 系统简介

这是一个基于**知识图谱**和**LLVM语言模型**的混合问答系统，专门用于解答大学数据结构课程的相关问题。系统结合了知识图谱的准确性和语言模型的灵活性，为用户提供准确、详细且易于理解的回答。

## 核心特性

### 1. RAG混合问答架构
- **知识图谱检索**：从预构建的数据结构知识图谱中提取相关概念和关系
- **LLVM语言模型**：使用大语言模型生成自然、详细的回答
- **检索增强生成**：将知识图谱的准确性与语言模型的表达能力相结合

### 2. 智能关键词提取
- 自动识别问题中的数据结构概念
- 支持同义词匹配（如"栈"匹配"堆栈"、"stack"）
- 拼音输入支持（如输入"zhan"匹配"栈"）
- 模糊匹配容错

### 3. 上下文感知
- 提取问题的核心概念
- 获取相关概念和关系
- 构建完整的知识上下文供模型使用

### 4. 可视化反馈
- 显示匹配的关键词
- 展示匹配的概念
- 标识回答来源（AI模型/知识图谱）

## 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                    用户提问                                  │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│           知识图谱检索器 (KnowledgeGraphRetriever)            │
│  ├─ 关键词提取                                              │
│  ├─ 概念匹配                                                │
│  ├─ 关系查询                                                │
│  └─ 相关性评分                                              │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│            RAG上下文构建器 (RAGContextBuilder)                │
│  ├─ 检索结果整合                                            │
│  ├─ 相关概念扩展                                            │
│  └─ 引用信息生成                                            │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│              RAG问答系统 (RAGQASystem)                       │
│  ├─ 构建提示词（包含知识图谱上下文）                          │
│  ├─ 调用LLVM语言模型                                         │
│  ├─ 生成回答                                                │
│  └─ 缓存结果                                                │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                    返回答答                                  │
│  ├─ 回答内容                                                │
│  ├─ 知识图谱匹配信息                                        │
│  └─ 回答来源标识                                            │
└─────────────────────────────────────────────────────────────┘
```

## 工作流程

1. **用户提问**：用户输入关于数据结构的问题
2. **关键词提取**：系统从问题中提取关键词（去除停用词，识别概念）
3. **概念匹配**：在知识图谱中匹配相关概念
4. **关系查询**：获取相关概念及其关系
5. **上下文构建**：构建包含核心概念和相关知识的上下文
6. **提示词生成**：将上下文格式化为语言模型的提示词
7. **模型调用**：调用LLVM语言模型生成回答
8. **结果返回**：返回答答，包含知识图谱匹配信息

## 文件结构

```
QA/
├── app.py                      # Flask应用主文件
├── hybrid_qa_system.py         # 混合问答系统核心
├── templates/
│   └── index.html             # 前端界面
└── README.md                  # 项目文档
```

## 安装与运行

### 1. 安装依赖

```bash
pip install flask requests
```

### 2. 配置LLVM模型（可选）

编辑 `../LLVM/config.json` 文件，配置API密钥：

```json
{
    "models": {
        "DeepSeek": {
            "api_key": "your-deepseek-api-key"
        }
    }
}
```

### 3. 运行系统

```bash
python app.py
```

系统将在 http://127.0.0.1:5001 运行

## 使用说明

### 基本使用

1. 打开浏览器访问 http://127.0.0.1:5001
2. 在输入框中输入数据结构相关问题
3. 点击发送或按回车键
4. 查看回答和知识图谱匹配信息

### 示例问题

- "什么是线性表？"
- "栈的特点是什么？"
- "二叉树有哪些遍历方式？"
- "什么是哈希表？"
- "快速排序的时间复杂度是多少？"

### 界面功能

- **聊天界面**：显示对话历史和当前回答
- **知识图谱匹配信息**：显示匹配的关键词、概念和回答来源
- **问题建议**：基于当前问题推荐相关问题
- **历史记录**：保存和查看历史对话

## 技术细节

### 知识图谱检索器 (KnowledgeGraphRetriever)

```python
class KnowledgeGraphRetriever:
    def extract_keywords(self, question: str) -> List[str]
    def match_concepts(self, keywords: List[str]) -> List[Dict]
    def retrieve(self, question: str, top_k: int = 5) -> List[Dict]
    def get_related_concepts(self, concept_name: str, depth: int = 1) -> List[Dict]
    def calculate_relevance_score(self, concept, question) -> float
```

### RAG上下文构建器 (RAGContextBuilder)

```python
class RAGContextBuilder:
    def build_context(self, question: str) -> Dict
    # 返回包含 keywords, matched_concepts, retrieved_concepts, related_concepts, citations
```

### RAG问答系统 (RAGQASystem)

```python
class RAGQASystem:
    def answer(self, question: str) -> Dict
    def get_suggestions(self, question: str) -> List[str]
```

## 性能优化

1. **概念索引**：预构建概念索引，加速匹配速度
2. **响应缓存**：缓存常见问题的回答
3. **关系图**：预构建关系图，快速查询相关概念

## 扩展开发

### 添加新的同义词

在 `KnowledgeGraphRetriever._get_synonyms()` 方法中添加：

```python
def _get_synonyms(self, concept_name: str) -> List[str]:
    synonyms = {
        "新概念": ["同义词1", "同义词2"],
        # ...
    }
    return synonyms.get(concept_name, [])
```

### 更换语言模型

```python
qa_system = RAGQASystem(model_name="Doubao")  # 或 "Wenxin", "DeepSeek"
```

## 注意事项

1. **API密钥**：使用真实API时需要配置正确的API密钥
2. **网络连接**：调用在线模型需要网络连接
3. **知识图谱**：确保知识图谱数据文件存在且格式正确

## 更新日志

### 2026-03-26
- 初始版本
- 实现知识图谱和LLVM语言模型的混合问答
- 添加关键词提取和概念匹配
- 实现可视化界面

### 2026-05-17
- 重命名核心类：`KnowledgeGraphMatcher` → `KnowledgeGraphRetriever`，`HybridQASystem` → `RAGQASystem`
- 新增 `RAGContextBuilder` 独立上下文构建器
- 修复 `/api/ask` 接口返回字段缺失问题
- 修复 `/api/concepts` 属性引用错误
- 优化导入，移除未使用的类型标注
- 新增LLM模拟响应检测：当LLM返回模拟响应时自动回退到知识图谱直接回答
- 修复 `data_import_tool.py` 控制台编码问题

## 联系方式

如有问题或建议，欢迎反馈。
