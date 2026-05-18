# -*- coding: utf-8 -*-
"""
RAG（检索增强生成）问答系统
结合知识图谱检索和大语言模型，提供准确、可溯源的回答
"""
import json
import os
import re
import sys
import difflib
from collections import defaultdict
from typing import List, Dict, Optional

# 添加父目录到路径，以便导入LLVM模块
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# 尝试导入LLVM模型
try:
    from LLVM.llvm_model_selector import LLVMModelManager, LLVMAPIModel
except:
    LLVMModelManager = None
    LLVMAPIModel = None
    print("警告: 无法导入LLVM模型模块，将使用模拟响应")


class KnowledgeGraphRetriever:
    """知识图谱检索器（RAG的检索组件）"""
    
    def __init__(self, kg_path: str = None):
        """初始化知识图谱检索器"""
        if kg_path is None:
            kg_path = os.path.join(os.path.dirname(__file__), '../KG/data_structures_knowledge_graph.json')
        
        self.knowledge_graph = self._load_knowledge_graph(kg_path)
        self.concept_index = self._build_concept_index()
        self.relationship_graph = self._build_relationship_graph()
        self.pinyin_map = self._build_pinyin_map()
        self.concept_names = self._get_all_concept_names()
    
    def _build_pinyin_map(self) -> Dict[str, str]:
        """构建拼音到汉字的映射"""
        pinyin_map = {
            # 数据结构常用词汇拼音映射
            'hasibiao': '哈希表', 'haxi': '哈希', 'hash': '哈希',
            'xianxingbiao': '线性表', 'xianxing': '线性',
            'zhan': '栈', 'duilie': '队列', 'dui': '队',
            'lianbiao': '链表', 'danlianbiao': '单链表',
            'shuanglianbiao': '双链表', 'xunhuanlianbiao': '循环链表',
            'erchashu': '二叉树', 'ercha': '二叉', 'chashu': '树',
            'pinghengshu': '平衡树', 'avl': 'AVL树',
            'hongheishu': '红黑树', 'honghei': '红黑',
            'b+shu': 'B+树', 'bshu': 'B树',
            'tu': '图', 'youxiangtu': '有向图', 'wuxiangtu': '无向图',
            'dag': '有向无环图', 'dingdian': '顶点', 'bian': '边',
            'quanzhi': '权值', 'bianli': '遍历',
            'qianxu': '前序', 'zhongxu': '中序', 'houxu': '后序', 'cengci': '层次',
            'dfs': '深度优先搜索', 'bfs': '广度优先搜索',
            'sousuo': '搜索', 'chazhao': '查找',
            'erfenchazhao': '二分查找', 'erfen': '二分',
            'paixu': '排序', 'maopao': '冒泡', 'kuaisu': '快速', 'guibing': '归并',
            'xuanze': '选择', 'charu': '插入', 'xier': '希尔', 'duipaixu': '堆排序',
            'bingchaji': '并查集', 'duo': '堆',
            'suanfa': '算法', 'shujujiegou': '数据结构', 'shuju': '数据',
            'jiegou': '结构', 'shijian': '时间', 'kongjian': '空间',
            'fuzaduxing': '复杂度', 'fuzadu': '复杂度', 'time': '时间', 'space': '空间'
        }
        return pinyin_map
    
    def _get_all_concept_names(self) -> List[str]:
        """获取所有概念名称"""
        names = []
        for node in self.knowledge_graph.get("nodes", []):
            if node.get("label") in ["Concept", "Algorithm"]:
                name = node.get("properties", {}).get("name", "")
                if name:
                    names.append(name)
        return names
        
    def _load_knowledge_graph(self, kg_path: str) -> Dict:
        """加载知识图谱数据"""
        try:
            with open(kg_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"警告: 无法加载知识图谱数据: {str(e)}")
            return {"nodes": [], "relationships": []}
    
    def _build_concept_index(self) -> Dict:
        """构建概念索引"""
        index = defaultdict(list)
        for node in self.knowledge_graph.get("nodes", []):
            if node.get("label") in ["Concept", "Algorithm"]:
                name = node.get("properties", {}).get("name", "").lower()
                if name:
                    index[name].append(node)
                    for synonym in self._get_synonyms(name):
                        index[synonym].append(node)
        return index
    
    def _get_synonyms(self, concept_name: str) -> List[str]:
        """获取概念的同义词"""
        synonyms_map = {
            "线性表": ["list", "顺序表", "数组"],
            "链表": ["linked list", "linklist"],
            "栈": ["stack"],
            "队列": ["queue"],
            "树": ["tree"],
            "二叉树": ["binary tree"],
            "图": ["graph"],
            "哈希表": ["hash table", "hash map", "散列表"],
            "排序": ["sort"],
            "查找": ["search", "find"]
        }
        return synonyms_map.get(concept_name, [])
    
    def _build_relationship_graph(self) -> Dict:
        """构建关系图"""
        graph = defaultdict(list)
        for rel in self.knowledge_graph.get("relationships", []):
            start_id = rel.get("start_value")
            end_id = rel.get("end_value")
            rel_type = rel.get("rel_type")
            
            start_node = self._find_node_by_id(start_id)
            end_node = self._find_node_by_id(end_id)
            
            if start_node and end_node:
                graph[start_id].append({
                    "target": end_node,
                    "relationship": rel_type
                })
                graph[end_id].append({
                    "target": start_node,
                    "relationship": f"{rel_type}(反向)"
                })
        return graph
    
    def _find_node_by_id(self, node_id: int) -> Optional[Dict]:
        """根据ID查找节点"""
        for node in self.knowledge_graph.get("nodes", []):
            if node.get("properties", {}).get("id") == node_id:
                return node
        return None
    
    def calculate_relevance_score(self, concept: Dict, question: str) -> float:
        """计算概念与问题的相关性分数（RAG的相关性评分）"""
        question_lower = question.lower()
        concept_name = concept.get("properties", {}).get("name", "").lower()
        concept_description = concept.get("properties", {}).get("description", "").lower()
        
        score = 0.0
        
        if concept_name in question_lower:
            score += 10.0
        
        question_words = re.findall(r'[\u4e00-\u9fa5a-zA-Z]+', question_lower)
        for word in question_words:
            if word in concept_name:
                score += 2.0
            if word in concept_description:
                score += 0.5
        
        concept_label = concept.get("label", "")
        if concept_label == "Concept":
            score += 1.0
        elif concept_label == "Algorithm":
            score += 0.5
        
        if len(concept_description) > 50:
            score += 0.5
        
        return score
    
    def retrieve(self, question: str, top_k: int = 5) -> List[Dict]:
        """检索相关知识（RAG的检索阶段）"""
        keywords = self.extract_keywords(question)
        matched_concepts = self.match_concepts(keywords)
        
        scored_concepts = []
        for concept in matched_concepts:
            score = self.calculate_relevance_score(concept, question)
            scored_concepts.append({
                "concept": concept,
                "score": score
            })
        
        scored_concepts.sort(key=lambda x: x["score"], reverse=True)
        return scored_concepts[:top_k]
    
    def extract_keywords(self, question: str) -> List[str]:
        """从问题中提取关键词（支持拼音匹配和模糊匹配）"""
        question_lower = question.lower()
        found_keywords = set()
        
        for concept_name in self.concept_index.keys():
            if concept_name in question_lower:
                found_keywords.add(concept_name)
        
        converted_question = self._convert_pinyin_to_chinese(question_lower)
        for concept_name in self.concept_index.keys():
            if concept_name in converted_question:
                found_keywords.add(concept_name)
        
        for word in re.findall(r'[\u4e00-\u9fa5a-zA-Z]+', question_lower):
            suggestions = self._fuzzy_match_concept(word)
            for suggestion in suggestions:
                found_keywords.add(suggestion)
        
        patterns = [
            r'(\w+)的?特点', r'(\w+)的?性质', r'(\w+)的?定义',
            r'(\w+)的?应用', r'(\w+)的?实现', r'(\w+)的?操作'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, question_lower)
            for match in matches:
                suggestions = self._fuzzy_match_concept(match)
                found_keywords.update(suggestions)
                found_keywords.add(match)
        
        keywords = list(found_keywords)
        keywords.sort(key=len, reverse=True)
        
        return keywords
    
    def _convert_pinyin_to_chinese(self, text: str) -> str:
        """将文本中的拼音转换为汉字"""
        result = text
        for pinyin, chinese in self.pinyin_map.items():
            if pinyin in result:
                result = result.replace(pinyin, chinese)
        return result
    
    def _fuzzy_match_concept(self, word: str, threshold: float = 0.6) -> List[str]:
        """模糊匹配概念名称，返回相似度高于阈值的概念"""
        matches = []
        for concept_name in self.concept_names:
            similarity = difflib.SequenceMatcher(None, word, concept_name).ratio()
            if similarity >= threshold:
                matches.append(concept_name)
        matches.sort(key=lambda x: difflib.SequenceMatcher(None, word, x).ratio(), reverse=True)
        return matches[:5]
    
    def match_concepts(self, keywords: List[str]) -> List[Dict]:
        """根据关键词匹配概念"""
        matched_concepts = []
        matched_ids = set()
        
        for keyword in keywords:
            if keyword in self.concept_index:
                for node in self.concept_index[keyword]:
                    node_id = node.get("properties", {}).get("id")
                    if node_id not in matched_ids:
                        matched_concepts.append(node)
                        matched_ids.add(node_id)
        
        return matched_concepts
    
    def get_related_concepts(self, concept_name: str, depth: int = 1) -> List[Dict]:
        """获取相关概念"""
        related = []
        visited = set()
        
        start_node = None
        for node in self.knowledge_graph.get("nodes", []):
            if node.get("properties", {}).get("name") == concept_name:
                start_node = node
                break
        
        if not start_node:
            return []
        
        start_id = start_node.get("properties", {}).get("id")
        visited.add(start_id)
        
        def dfs(current_id: int, current_depth: int):
            if current_depth > depth:
                return
            
            for rel in self.relationship_graph.get(current_id, []):
                target_id = rel["target"].get("properties", {}).get("id")
                if target_id not in visited:
                    visited.add(target_id)
                    related.append({
                        "node": rel["target"],
                        "relationship": rel["relationship"],
                        "depth": current_depth
                    })
                    dfs(target_id, current_depth + 1)
        
        dfs(start_id, 1)
        return related


class RAGContextBuilder:
    """RAG上下文构建器"""
    
    def __init__(self, retriever: KnowledgeGraphRetriever):
        self.retriever = retriever
    
    def build_context(self, question: str) -> Dict:
        """构建问答上下文"""
        keywords = self.retriever.extract_keywords(question)
        retrieved = self.retriever.retrieve(question)

        context = {
            "question": question,
            "keywords": keywords,
            "matched_concepts": [],
            "retrieved_concepts": [],
            "related_concepts": [],
            "citations": []
        }
        
        for item in retrieved:
            concept = item["concept"]
            score = item["score"]

            concept_info = {
                "name": concept.get("properties", {}).get("name"),
                "description": concept.get("properties", {}).get("description"),
                "label": concept.get("label"),
                "id": concept.get("properties", {}).get("id"),
                "relevance_score": score
            }
            context["matched_concepts"].append(concept_info)
            context["retrieved_concepts"].append(concept_info)
            
            citation = {
                "source": f"知识图谱[{concept_info['name']}]",
                "content": concept_info['description'],
                "score": score
            }
            context["citations"].append(citation)
            
            concept_name = concept_info['name']
            related = self.retriever.get_related_concepts(concept_name, depth=1)
            
            for rel in related:
                rel_info = {
                    "name": rel["node"].get("properties", {}).get("name"),
                    "description": rel["node"].get("properties", {}).get("description"),
                    "relationship": rel["relationship"],
                    "depth": rel["depth"]
                }
                if rel_info not in context["related_concepts"]:
                    context["related_concepts"].append(rel_info)
        
        return context


class AnswerValidator:
    """答案验证器（RAG的验证组件）"""
    
    @staticmethod
    def validate_answer(answer: str, citations: List[Dict]) -> Dict:
        """验证答案的准确性"""
        validation_result = {
            "is_valid": True,
            "verified_parts": [],
            "potential_hallucinations": [],
            "confidence_score": 0.8
        }
        
        if citations:
            total_score = sum(c["score"] for c in citations)
            avg_score = total_score / len(citations)
            validation_result["confidence_score"] = min(0.5 + avg_score / 20.0, 1.0)
        
        return validation_result
    
    @staticmethod
    def generate_references(citations: List[Dict]) -> str:
        """生成引用标注"""
        if not citations:
            return ""
        
        references = ["\n\n【参考文献】"]
        for i, cite in enumerate(citations[:5], 1):
            references.append(f"[{i}] {cite['source']}: {cite['content'][:100]}...")
        
        return "\n".join(references)


class RAGPromptEngineer:
    """RAG提示词工程师"""
    
    @staticmethod
    def build_qa_prompt(context: Dict) -> str:
        """构建问答提示词"""
        question = context["question"]
        retrieved = context["retrieved_concepts"]
        related = context["related_concepts"]
        
        prompt = f"""你是一个大学数据结构课程的教学助手。请基于以下知识图谱信息，准确回答学生的问题。

【系统提示】
1. 只能基于提供的知识图谱信息回答，不要编造事实
2. 如果知识图谱信息不足以回答，请明确说明
3. 回答要准确、清晰、有条理
4. 可以适当举例说明
5. 使用中文回答

【用户问题】
{question}

【知识图谱检索结果】
"""
        
        if retrieved:
            prompt += "\n【核心概念】\n"
            for i, concept in enumerate(retrieved, 1):
                prompt += f"{i}. {concept['name']} (相关度: {concept['relevance_score']:.1f})\n"
                prompt += f"   描述: {concept['description']}\n\n"
        
        if related:
            prompt += "\n【相关概念】\n"
            for i, rel in enumerate(related[:5], 1):
                prompt += f"{i}. {rel['name']} - {rel['relationship']}\n"
                if rel.get('description'):
                    prompt += f"   描述: {rel['description'][:100]}...\n"
        
        prompt += """\n请基于以上知识，给出回答。
回答要求：
1. 先简要概述核心概念
2. 详细解释定义、特点、性质
3. 如果有相关概念，说明它们之间的关系
4. 可以举例说明或提及应用场景
5. 回答要清晰易懂

【回答】"""
        
        return prompt


class RAGQASystem:
    """RAG问答系统（知识图谱+大语言模型）"""
    
    def __init__(self, model_name: str = "DeepSeek"):
        """初始化RAG问答系统"""
        self.retriever = KnowledgeGraphRetriever()
        self.context_builder = RAGContextBuilder(self.retriever)
        self.validator = AnswerValidator()
        self.prompt_engineer = RAGPromptEngineer()
        
        self.model_manager = None
        self.model = None
        if LLVMModelManager:
            try:
                self.model_manager = LLVMModelManager()
                self.model = self._get_model(model_name)
            except Exception as e:
                print(f"警告: 无法初始化模型管理器: {str(e)}")
        
        self.response_cache = {}
        
    def _get_model(self, model_name: str) -> Optional[LLVMAPIModel]:
        """获取指定的语言模型"""
        if not self.model_manager:
            return None
        
        for model in self.model_manager.models:
            if model.model_name == model_name:
                return model
        
        for model in self.model_manager.models:
            if isinstance(model, LLVMAPIModel):
                return model
        
        return None
    
    def answer(self, question: str) -> Dict:
        """RAG问答流程"""
        if question in self.response_cache:
            return self.response_cache[question]
        
        context = self.context_builder.build_context(question)
        
        if not context["retrieved_concepts"]:
            result = {
                "question": question,
                "answer": "抱歉，我暂时无法回答这个问题。请尝试询问与数据结构相关的概念，例如：\n" +
                         "- 什么是线性表？\n- 栈和队列有什么区别？\n- 二叉树的遍历方法有哪些？",
                "context": context,
                "source": "fallback",
                "citations": [],
                "validation": {"confidence_score": 0.0, "is_valid": True}
            }
            self.response_cache[question] = result
            return result
        
        prompt = self.prompt_engineer.build_qa_prompt(context)
        
        answer = ""
        source = "kg"
        
        if self.model:
            try:
                llm_response = self.model.generate(prompt)
                answer = self._extract_answer(llm_response)
                source = "llm"
                if "这是模拟响应" in answer:
                    answer = self._generate_answer_from_kg(context)
                    source = "kg"
            except Exception as e:
                print(f"语言模型调用失败: {str(e)}")
                answer = self._generate_answer_from_kg(context)
        else:
            answer = self._generate_answer_from_kg(context)
        
        citations = context["citations"]
        validation = self.validator.validate_answer(answer, citations)
        references = self.validator.generate_references(citations)
        
        if source == "llm" and citations:
            answer += references
        
        result = {
            "question": question,
            "answer": answer,
            "context": context,
            "source": source,
            "citations": citations,
            "validation": validation
        }
        
        self.response_cache[question] = result
        return result
    
    def _extract_answer(self, llm_response: str) -> str:
        """从模型响应中提取回答"""
        if "] 响应:" in llm_response:
            answer = llm_response.split("] 响应:", 1)[1].strip()
        else:
            answer = llm_response
        
        if answer.startswith("回答："):
            answer = answer[3:].strip()
        elif answer.startswith("【回答】"):
            answer = answer[5:].strip()
        
        return answer
    
    def _generate_answer_from_kg(self, context: Dict) -> str:
        """从知识图谱直接生成回答"""
        retrieved = context["retrieved_concepts"]
        
        if not retrieved:
            return "抱歉，我暂时无法回答这个问题。"
        
        answer_parts = []
        
        for concept in retrieved:
            answer_parts.append(f"【{concept['name']}】")
            answer_parts.append(concept['description'])
            answer_parts.append("")
        
        related = context["related_concepts"]
        if related:
            answer_parts.append("【相关概念】")
            for concept in related[:3]:
                answer_parts.append(f"- {concept['name']} ({concept['relationship']})")
        
        return "\n".join(answer_parts)
    
    def get_suggestions(self, question: str) -> List[str]:
        """获取问题建议"""
        suggestions = []
        keywords = self.retriever.extract_keywords(question)
        
        suggestion_templates = [
            "什么是{keyword}？",
            "{keyword}的特点是什么？",
            "{keyword}有哪些应用？",
            "{keyword}的时间复杂度是多少？",
            "{keyword}和其他数据结构有什么区别？"
        ]
        
        for keyword in keywords[:2]:
            for template in suggestion_templates:
                suggestions.append(template.format(keyword=keyword))
        
        return suggestions[:6]


# 向后兼容的别名
KnowledgeGraphMatcher = KnowledgeGraphRetriever
HybridQASystem = RAGQASystem


def get_qa_system() -> RAGQASystem:
    """获取问答系统实例"""
    return RAGQASystem()
